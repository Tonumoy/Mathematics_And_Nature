cd /home/claude/sc18
for a in 0 6 12 18 24 30 36 42 48; do b=$((a+6)); f=parts/p$(printf %02d $a).mp4; [ $a = 48 ] && b=52.135; [ -s $f ] || python3 render.py vid $a $b $f; done
echo DONE > parts/done
