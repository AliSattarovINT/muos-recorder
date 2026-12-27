#!/bin/sh
set -e
[ "$(uname -r)" = "4.9.170" ] || exit 0
[ "$(uname -v)" = "#11 SMP PREEMPT Wed Dec 24 23:14:11 CST 2025" ] || exit 0
cd /mnt/mmc/MUOS/application/RECORDER/modules
/usr/bin/sha256sum -c - <<EOF
de81d77579e253635d3449fe17f73a38723c8cb3184eeaef750ebfcbe2488375  snd-hwdep.ko
ad94df4acf628d4c952cbbfde4a63a87f471f5aa428a3898dfd96c84245cd58e  snd-usbmidi-lib.ko
f45b3c3347397815faa6d1aff49dd70d2f79cd3cefcc264a333e91e4040f1570  snd-usb-audio.ko
EOF
for driver in snd-hwdep snd-usbmidi-lib snd-usb-audio; do
    name=$(echo "$driver" | tr - _)
    if [ ! -d "/sys/module/$name" ]; then
        /sbin/insmod "./$driver.ko"
    fi
done
