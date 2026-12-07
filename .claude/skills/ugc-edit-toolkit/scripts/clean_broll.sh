#!/bin/bash
# clean_broll.sh <src_dir> <names...>: stabilise (vidstab) + light denoise B-roll, keep 720x1280 full-range; originals -> src_dir/orig/
d=$1; shift; mkdir -p $d/orig $d/tmp
for n in "$@"; do
  [ -f $d/orig/$n.mp4 ] || cp $d/$n.mp4 $d/orig/$n.mp4
  i=$d/orig/$n.mp4
  ffmpeg -v error -y -i $i -vf "vidstabdetect=shakiness=6:accuracy=15:result=$d/tmp/$n.trf" -f null - || exit 1
  ffmpeg -v error -y -i $i -vf "vidstabtransform=input=$d/tmp/$n.trf:smoothing=18:zoom=4:optzoom=0:interpol=bicubic,hqdn3d=2.5:2:4:3,format=yuvj420p" \
    -c:v libx264 -crf 10 -preset slow -pix_fmt yuvj420p -color_range pc -c:a copy $d/$n.mp4 || exit 1
  echo done $n
done
