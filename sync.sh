#!/usr/bin/env bash
# Rebuild the packwiz manifest from the Prism instance, verify it, and optionally publish it.
#
#   ./sync.sh                 rebuild + verify, commit locally if anything changed
#   ./sync.sh "message"       same, with your own commit message
#   ./sync.sh "message" push  also push to GitHub (this is what your friend's game picks up)
#
# Run it with the game closed, after every mod or config change you want your friend to get.
set -euo pipefail
cd "$(dirname "$0")"
MC=".."                                   # the instance's minecraft folder
MSG="${1:-Update pack}"
PW="${PACKWIZ:-$(command -v packwiz || echo 'nix run nixpkgs#packwiz --')}"

echo "== jars without a Prism record (added by hand? they will NOT reach your friend)"
python3 -I - <<'EOF'
import pathlib, re
idx = set()
for f in pathlib.Path('../mods/.index').glob('*.pw.toml'):
    m = re.search(r"^filename = ['\"](.*)['\"]\s*$", f.read_text(), re.M)
    if m: idx.add(m.group(1))
missing = sorted(j.name for j in pathlib.Path('../mods').glob('*.jar') if j.name not in idx and not j.name.startswith('hubbycraft_packs-'))   # our own pack mod is copied below
print('\n'.join('  ' + j for j in missing) or '  none')
EOF

echo "== rebuilding mods, resource packs and config"
rm -f mods/*.pw.toml
python3 -I tools/convert.py "$MC/mods/.index" mods
rm -f resourcepacks/*.pw.toml; mkdir -p resourcepacks
python3 -I tools/convert.py "$MC/resourcepacks/.index" resourcepacks     # downloaded resource packs, same way as mods
rm -f mods/hubbycraft_packs-*.jar
cp "$MC"/mods/hubbycraft_packs-*.jar mods/      # our own resource-pack mod (built by tools/hubbycraft-packs/build.sh): shipped as a plain file
rm -rf config defaultconfigs
git -C "$MC" ls-files -z config defaultconfigs | (cd "$MC" && xargs -0 -I{} cp --parents "{}" "$OLDPWD/")
$PW refresh >/dev/null
python3 -I tools/preserve.py
$PW refresh >/dev/null

echo "== verifying hashes and download links"
python3 -I tools/verify.py

git add -A
if git diff --cached --quiet; then echo "== nothing changed"; exit 0; fi
git diff --cached --stat | tail -5
git commit -q -m "$MSG"
echo "== committed: $MSG"
if [ "${2:-}" = "push" ]; then git push && echo "== pushed"; else echo "== not pushed (add 'push' as the second argument)"; fi
