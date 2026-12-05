#!/usr/bin/env bash
# Publishes the advisor's page at https://tccept.brunokobi.tech (vpsrafa, container tccept-web).
# Run after `python scripts/make_figures.py`. Needs SSH access to the VPS:
#   TCCEPT_SSH_KEY=<path to key> scripts/deploy_pagina.sh
# The page is public. Since the OSF registration (2026-12-05) it also shows the pre-registered results.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOST="${TCCEPT_HOST:-ubuntu@130.61.140.66}"
KEY="${TCCEPT_SSH_KEY:?set TCCEPT_SSH_KEY to the VPS SSH key path}"
SSH_OPTS=(-i "$KEY" -o BatchMode=yes -o IdentitiesOnly=yes)
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT

# index.html is written for the Claude artifact host, which adds the document skeleton;
# a plain web server needs it in the file.
{
  printf '<!doctype html>\n<html lang="pt-BR">\n<head>\n'
  printf '<meta charset="utf-8">\n'
  printf '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
  printf '<meta name="description" content="Aderência territorial dos cursos técnicos da Rede Federal: classificador CNAE → curso, índice Q, convergência T × O, poder e revisão sistemática (TCC, IFSul).">\n'
  printf '%s\n' '<link rel="icon" type="image/png" href="assets/favicon.png">'
  printf '%s\n' '<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">'
  printf '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%%}[hidden]{display:none!important}</style>\n'
  printf '</head>\n<body>\n'
  # Site only (not the Claude artifact): logo with an explicit "not official" note.
  grep -v '^<meta charset' "$ROOT/reports/pagina/index.html" | sed 's|<!--logo-->|<div class="brand"><img src="assets/logo.png" alt="Símbolo dos Institutos Federais"><small>Página pessoal de pesquisa de TCC, não oficial do IFSul nem da Rede Federal.</small></div>|'
  printf '\n</body>\n</html>\n'
} > "$BUILD/index.html"
cp "$ROOT/reports/figures/pagina_dados.json" "$BUILD/dados.json"

scp -q "${SSH_OPTS[@]}" "$BUILD/index.html" "$BUILD/dados.json" "$HOST:/var/www/tccept/web/"
ssh "${SSH_OPTS[@]}" "$HOST" "mkdir -p /var/www/tccept/web/assets"
scp -q "${SSH_OPTS[@]}" "$ROOT"/reports/pagina/assets/*.png "$HOST:/var/www/tccept/web/assets/"
code=$(curl -s -o /dev/null -w '%{http_code}' https://tccept.brunokobi.tech/)
echo "https://tccept.brunokobi.tech -> HTTP $code"
