#!/bin/sh
# Construit le dossier "dist" publié par GitHub Pages (via .github/workflows/pages.yml) : uniquement les
# fichiers du site. Les sources (_outils, supabase, README…) ne sont jamais publiées.
set -e
rm -rf dist
mkdir -p dist
cp *.html robots.txt sitemap.xml llms.txt favicon.ico site.webmanifest CNAME .nojekyll _headers _redirects dist/
cp -r assets soins journal institut-beaute dist/
mkdir -p dist/lib && cp lib/giftCardDraw.js dist/lib/
# Minification CSS/JS (les sources restent lisibles ; si esbuild est indisponible, on publie tel quel)
if command -v npx >/dev/null 2>&1; then
  for f in dist/assets/*.css dist/assets/*.js dist/lib/*.js; do
    npx -y esbuild@0.24.0 "$f" --minify --log-level=error --outfile="$f.min" && mv "$f.min" "$f" || rm -f "$f.min"
  done
fi
# Feuilles de style intégrées dans chaque page : plus aucune requête CSS ne bloque l'affichage
python3 - <<'PY'
import glob, os, re
for page in glob.glob("dist/**/*.html", recursive=True):
    html = open(page, encoding="utf-8").read()
    def inline(m):
        css = os.path.normpath(os.path.join(os.path.dirname(page), m.group(1)))
        if not os.path.isfile(css):
            return m.group(0)
        return "<style>" + open(css, encoding="utf-8").read().strip() + "</style>"
    new = re.sub(r'<link rel="stylesheet" href="((?:\.\./)*assets/[a-z-]+\.css)">', inline, html)
    if new != html:
        open(page, "w", encoding="utf-8").write(new)
PY
echo "Site prêt dans dist/ ($(find dist -type f | wc -l) fichiers)"
