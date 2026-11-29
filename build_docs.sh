#!/bin/sh
# Builds the documentation in two versions, in dist/:
#   neuroimagym-docs-html.zip   the website, to unzip and open (index.html) with a browser, no server needed
#   neuroimagym-docs.pdf        every page in one PDF
# Needs uv, and Google Chrome or Chromium (for the PDF). Run it from this folder: ./build_docs.sh
set -e
cd "$(dirname "$0")"

mkdocs() { uvx --with mkdocs-material --with mkdocs-print-site-plugin --with mkdocs-git-revision-date-localized-plugin mkdocs "$@"; }
rm -rf dist && mkdir -p dist

# The HTML version: plain .html links and the offline search, so it works from a folder
OFFLINE=true mkdocs build --no-directory-urls --site-dir dist/neuroimagym-docs-html
(cd dist && zip -qr neuroimagym-docs-html.zip neuroimagym-docs-html)

# The PDF: print the one-page version of the site
for c in "$CHROME" google-chrome google-chrome-stable chromium chromium-browser \
         "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
         "/Applications/Chromium.app/Contents/MacOS/Chromium"; do
  [ -n "$c" ] && command -v "$c" >/dev/null 2>&1 && CHROME=$c && break
done
[ -n "$CHROME" ] || { echo "No Chrome or Chromium found for the PDF (set CHROME=...)" >&2; exit 1; }
"$CHROME" --headless --disable-gpu --no-sandbox --no-pdf-header-footer --virtual-time-budget=10000 --blink-settings=preferredColorScheme=1 \
  --print-to-pdf="$PWD/dist/neuroimagym-docs.pdf" "file://$PWD/dist/neuroimagym-docs-html/print_page.html" 2>/dev/null

echo "Built dist/neuroimagym-docs-html.zip and dist/neuroimagym-docs.pdf"
