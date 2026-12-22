#!/bin/bash
# usage: mix.sh music.mp3 out.wav
M=$1; O=$2
ffmpeg -y -v error -i vo_raw.mp3 -i $M -i sfx_Quiet_.mp3 -i sfx_Deep_s.mp3 -i sfx_Bright.mp3 -filter_complex "
[0]atempo=1.07,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,volume=1.0,apad=whole_dur=51.2[vo];
[vo]asplit=2[vo1][vosc];
[1]highpass=f=30,volume=0.55,atrim=0:51.2,afade=t=out:st=50.4:d=0.8[mu];
[mu][vosc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mud];
[2]volume=0.35,adelay=10840|10840[ty];
[3]asplit=6[w1][w2][w3][w4][w5][w6];
[w1]volume=0.45,adelay=3900|3900[a1];[w2]volume=0.45,adelay=12950|12950[a2];[w3]volume=0.45,adelay=27900|27900[a3];
[w4]volume=0.55,adelay=35100|35100[a4];[w5]volume=0.45,adelay=40600|40600[a5];[w6]volume=0.45,adelay=48150|48150[a6];
[4]volume=0.6,adelay=34250|34250[ch];
[vo1][mud][ty][a1][a2][a3][a4][a5][a6][ch]amix=inputs=10:normalize=0:duration=first,atrim=0:51.2[mx]" -map "[mx]" -ar 48000 -ac 2 pre.wav
J=$(ffmpeg -hide_banner -v info -i pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
II=$(echo "$J"|jq -r .input_i); TP=$(echo "$J"|jq -r .input_tp); LR=$(echo "$J"|jq -r .input_lra); TH=$(echo "$J"|jq -r .input_thresh); OF=$(echo "$J"|jq -r .target_offset)
ffmpeg -y -v error -i pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$II:measured_TP=$TP:measured_LRA=$LR:measured_thresh=$TH:offset=$OF:linear=true -ar 48000 $O
ffmpeg -v error -i $O -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
