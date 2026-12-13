# usage: bash tts.sh  (run in the video folder) -> audio/raw.wav from lines.txt + voices.txt
# "PAUSE|secs" lines insert silence (action beats with no speech)
set -e
mkdir -p audio/lines; i=0; : > audio/lines/list.txt
while IFS='|' read -r who text; do
  i=$((i+1)); n=$(printf %02d $i)
  if [ "$who" = PAUSE ]; then
    ffmpeg -nostdin -y -v error -f lavfi -i anullsrc=r=48000:cl=mono -t "$text" audio/lines/$n.wav
  else
    read -r _ v r p < <(grep "^$who " voices.txt)
    for try in 1 2 3 4 5; do
      [ -s audio/lines/$n.mp3 ] && break
      edge-tts --proxy "$HTTPS_PROXY" -v $v --rate=$r --pitch=$p -t "$text" --write-media audio/lines/$n.mp3 >/dev/null 2>&1 </dev/null || sleep 3
    done
    ffmpeg -nostdin -y -v error -i audio/lines/$n.mp3 -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.16" -ar 48000 -ac 1 audio/lines/$n.wav
  fi
  echo "file '$n.wav'" >> audio/lines/list.txt
done < lines.txt
ffmpeg -y -v error -f concat -safe 0 -i audio/lines/list.txt -c pcm_s16le audio/raw.wav
ffprobe -v error -show_entries format=duration -of csv=p=0 audio/raw.wav
