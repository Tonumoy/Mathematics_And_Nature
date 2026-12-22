#!/bin/bash
cd /home/claude/fc8
python3 edit.py 0 869 | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p v2A.mp4 &
python3 edit.py 869 1738 | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p v2B.mp4 &
wait
printf "file v2A.mp4\nfile v2B.mp4\n" > v2parts.txt
ffmpeg -y -loglevel error -f concat -i v2parts.txt -c copy v2_video.mp4
for m in A B; do ffmpeg -y -loglevel error -i v2_video.mp4 -i mix_$m.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 22 -c:a aac -b:a 256k -shortest -movflags +faststart FC8v2_1080_music$m.mp4; done
echo BUILT > build2.done
