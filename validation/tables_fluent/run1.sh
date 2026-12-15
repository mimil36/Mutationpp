#!/bin/bash
# usage: run1.sh name xmlname elements index pressure
o=/home/claude/tables/raw/$1_$4.dat
[ -s $o ] && exit 0
/home/claude/bbuild/src/apps/mppequil --no-header --scientific 8 -T 200:10:24000 -P $5 -m 0,3,10,9,32,35,37,38,39,40 --elem-x $3 /home/claude/tables/xml/$2.xml > $o.tmp && mv $o.tmp $o
