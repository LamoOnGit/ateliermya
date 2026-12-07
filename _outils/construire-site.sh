#!/bin/sh
# Construit le dossier "dist" publié par GitHub Pages (via .github/workflows/pages.yml) : uniquement les
# fichiers du site. Les sources (_outils, supabase, README…) ne sont jamais publiées.
set -e
rm -rf dist
mkdir -p dist
cp *.html robots.txt sitemap.xml favicon.ico site.webmanifest CNAME .nojekyll _headers _redirects dist/
cp -r assets soins journal dist/
mkdir -p dist/lib && cp lib/giftCardDraw.js dist/lib/
# Minification CSS/JS (les sources restent lisibles ; si esbuild est indisponible, on publie tel quel)
if command -v npx >/dev/null 2>&1; then
  for f in dist/assets/*.css dist/assets/*.js dist/lib/*.js; do
    npx -y esbuild@0.24.0 "$f" --minify --log-level=error --outfile="$f.min" && mv "$f.min" "$f" || rm -f "$f.min"
  done
fi
echo "Site prêt dans dist/ ($(find dist -type f | wc -l) fichiers)"
