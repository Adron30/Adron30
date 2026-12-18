#!/bin/bash
# Downloads the OFL / Apache fonts the artwork is lettered with into fonts/ (they are not committed)
cd "$(dirname "$0")/../fonts" || exit 1
for font_path in ofl/anton/Anton-Regular.ttf ofl/delagothicone/DelaGothicOne-Regular.ttf ofl/sedgwickave/SedgwickAve-Regular.ttf \
                 apache/permanentmarker/PermanentMarker-Regular.ttf ofl/spacemono/SpaceMono-Bold.ttf ofl/spacemono/SpaceMono-Regular.ttf; do
  curl -sSLO "https://raw.githubusercontent.com/google/fonts/main/$font_path"
done
