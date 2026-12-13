#!/bin/bash
for f in /home/claude/sprites_dl/cries/cries/pokemon/latest/*.ogg; do
  id=$(basename $f .ogg)
  r=$(ffprobe -v error -show_entries stream=sample_rate,channels,codec_name,bit_rate:format=duration -of csv=p=0:s=, "$f" | tr '\n' ',')
  echo "$id,$r"
done
