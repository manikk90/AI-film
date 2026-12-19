export SNAP=$PWD/opentoonz
export HOME=$PWD/ot-home
mkdir -p "$HOME"
export QT_QPA_PLATFORM=offscreen
export QT_PLUGIN_PATH=$SNAP/usr/lib/x86_64-linux-gnu/qt5/plugins
export LD_LIBRARY_PATH=$SNAP/lib:$SNAP/lib/x86_64-linux-gnu:$PWD/pcre/lib/x86_64-linux-gnu:$SNAP/lib/opentoonz:$SNAP/usr/lib/x86_64-linux-gnu:$SNAP/usr/lib/x86_64-linux-gnu/blas:$SNAP/usr/lib/x86_64-linux-gnu/pulseaudio:$SNAP/usr/lib/x86_64-linux-gnu/lapack:$SNAP/usr/lib
ldd "$SNAP/bin/OpenToonz" |grep 'not found'|sort -u|head
timeout 15 "$SNAP/bin/opentoonz" -release
