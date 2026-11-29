#!/bin/bash
# two-pass loudnorm to -14 LUFS, TP -1.5, highpass 30 Hz
in=$1; out=$2
J=$(ffmpeg -hide_banner -i $in -af "highpass=f=30,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -loglevel error -y -i $in -af "highpass=f=30,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 $out
