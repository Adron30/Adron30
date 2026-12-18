#!/bin/bash
# shoot.sh <asset.svg> <width> <height> <out.png> [milliseconds] : rasterises one asset in headless Chrome,
# with every animation frozen at the given time (default 300 ms, the resting frame)
asset="$1"; width="$2"; height="$3"; out="$4"; frozen_milliseconds="${5:-300}"
jobs_file=$(mktemp -t jobs).json
cat > "$jobs_file" <<EOF
[{"name":"shot","url":"file://$PWD/$asset","w":$width,"h":$height,"dpr":1,"load":1500,"wait":300,
  "js":"document.getAnimations().forEach(animation => { animation.pause(); animation.currentTime = $frozen_milliseconds; })"}]
EOF
output_directory=$(mktemp -d)
node ~/Personal/Portfolio/tools/shot.mjs "$output_directory" "$jobs_file" >/dev/null && mv "$output_directory/shot.png" "$out"
