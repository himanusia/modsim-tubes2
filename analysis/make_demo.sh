#!/bin/zsh
# Membuat video demo, potret, dan GIF dari jejak run "08a" dan "08b".
# Pemakaian: ./analysis/make_demo.sh   (setelah experiments/run_all.sh)
set -e
cd "$(dirname "$0")/.."
PY=.venv/bin/python
$PY analysis/render_video.py --trace out/jejak-a.csv --video out/demo-a.mp4 \
    --snapshot figures/fig08-snapshot.png --frames out/frames-a
$PY analysis/render_video.py --trace out/jejak-b.csv --video out/demo-b.mp4 --frames out/frames-b
printf "file 'demo-a.mp4'\nfile 'demo-b.mp4'\n" > out/concat.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/concat.txt -c copy out/murmuration-demo.mp4
# GIF: 10 dtk bagian predator, 6 dtk vorteks (560 px, 12 fps)
for spec in "b 10 murmuration-10s" "a 6 murmuration-vortex-6s"; do
  set -- ${=spec}
  ffmpeg -y -loglevel error -t $2 -i out/demo-$1.mp4 \
    -vf "fps=12,scale=560:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" \
    out/$3.gif
done
rm -rf out/frames-a out/frames-b out/concat.txt out/demo-a.mp4 out/demo-b.mp4
echo "video: out/murmuration-demo.mp4"
