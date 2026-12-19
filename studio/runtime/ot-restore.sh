set -eu
test ! -d opentoonz
curl -fsSL https://api.snapcraft.io/api/v1/snaps/download/HTev6avMc4eUnPNUYlzL2sgmCHcanYNu_147.snap -o opentoonz.snap
python verifysnap.py
curl -fsSL https://deb.debian.org/debian/pool/main/s/squashfs-tools/squashfs-tools_4.6.1-1_amd64.deb -o squash.deb
curl -fsSL https://deb.debian.org/debian/pool/main/l/lzo2/liblzo2-2_2.10-3+b1_amd64.deb -o lzo.deb
curl -fsSL https://deb.debian.org/debian/pool/main/p/pcre3/libpcre3_8.39-15_amd64.deb -o pcre.deb
sha256sum -c deb.sha256
dpkg-deb -x squash.deb sq
dpkg-deb -x lzo.deb sq
dpkg-deb -x pcre.deb pcre
LD_LIBRARY_PATH=$PWD/sq/usr/lib/x86_64-linux-gnu sq/usr/bin/unsquashfs -no-progress -p 3 -d opentoonz opentoonz.snap
bash ot.sh
