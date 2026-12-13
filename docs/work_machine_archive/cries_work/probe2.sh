#!/bin/bash
for f in /home/claude/sprites_dl/cries/cries/pokemon/latest/*.ogg; do
  id=$(basename $f .ogg)
  d=$(ffprobe -v error -show_entries format=duration,format_name -of csv=p=0:s=, "$f")
  a=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,sample_rate,channels -of csv=p=0:s=, "$f")
  ns=$(ffprobe -v error -show_entries stream=index -of csv=p=0 "$f" | wc -l)
  t=$(ffprobe -v error -show_entries format_tags:stream_tags -of compact=p=0 "$f" | tr '\n' ' ' | tr ',' ';')
  echo "$id,$a,$d,$ns,$t"
done
