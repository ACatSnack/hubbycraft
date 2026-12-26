#!/usr/bin/env bash
# Rebuild mods/hubbycraft_packs-<version>.jar from the packs in this folder.
# Needs a JDK 21 (javac + jar) and the NeoForge libraries Prism downloaded for the instance.
set -euo pipefail
cd "$(dirname "$0")"
JDK="${JDK:-$(dirname "$(command -v javac || echo /nix/store/riggdjaxhxdg4xglph67i55g8kwndv8l-openjdk-21.0.13.1+2/bin/javac)")}"
L="${PRISM_LIBS:-$HOME/.local/share/PrismLauncher/libraries}"
NF="$L/net/neoforged/neoforge/21.1.268"
MC="$(ls "$L"/net/minecraft/client/1.21.1-*/client-1.21.1-*-srg.jar | head -1)"
CP="$NF/neoforge-21.1.268-client.jar:$NF/neoforge-21.1.268-universal.jar:$MC"
for j in $(find "$L" -name '*.jar' | grep -vE 'neoforge-21|installer|binarypatcher|jarsplitter|cli-utils|AutoRenaming|mergetool|srgutils|/minecraft/client/|natives|/net/neoforged/neoforge/'); do CP="$CP:$j"; done
OUT="$(mktemp -d)"; trap 'rm -rf "$OUT"' EXIT
"$JDK/javac" --release 21 -proc:none -cp "$CP" -d "$OUT" src/hubbycraft/packs/*.java
mkdir -p "$OUT/META-INF"; cp META-INF/neoforge.mods.toml "$OUT/META-INF/"; cp pack.mcmeta "$OUT/"; cp -r resourcepacks "$OUT/"
VERSION="$(grep -m1 '^version' META-INF/neoforge.mods.toml | sed -E 's/.*"(.*)".*/\1/')"
JAR="../../../mods/hubbycraft_packs-$VERSION.jar"
rm -f ../../../mods/hubbycraft_packs-*.jar
"$JDK/jar" --create --file "$JAR" -C "$OUT" .
echo "built $JAR"
