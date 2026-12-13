#!/bin/bash
set -e
cd /home/claude/fc7
N=1759; H=$((N/2))
python3 comp.py 0 $H | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p partA.mp4 &
python3 comp.py $H $N | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p partB.mp4 &
wait
printf "file partA.mp4\nfile partB.mp4\n" > parts.txt
ffmpeg -y -loglevel error -f concat -i parts.txt -c copy video_1080.mp4
ffmpeg -y -loglevel error -i video_1080.mp4 -i mix_B.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest FC7_forever_1080.mp4
ffmpeg -y -loglevel error -i video_1080.mp4 -i mix_B.wav -map 0:v -map 1:a -vf "scale=2160:3840:flags=lanczos,hqdn3d=1:1:3:3" -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart FC7_forever_4K.mp4
ls -la FC7_forever_*.mp4
