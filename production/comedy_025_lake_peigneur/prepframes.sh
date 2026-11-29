set -eu
for key in cutaway reversal; do
    while ! ffprobe -v error -show_entries format=duration -of csv=p=0 "$key.mp4" >/dev/null 2>&1; do sleep 2;done
    mkdir -p "${key}_frames"
    ffmpeg -y -v error -threads 1 -i "$key.mp4" -vf scale=720:1280 -q:v 2 -threads 1 "${key}_frames/%04d.jpg"
done
touch frames.ready
