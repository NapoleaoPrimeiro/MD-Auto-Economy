#!/bin/bash
# Compare a build with 1.4 using the same HOI4 metadata and MD definitions.
set -eu
cd "$(dirname "$0")"/cw
build=${1:-full}
out=${2:-out}
mod="../build/$build/MD_Auto_Economy"
test -s "$mod/common/scripted_effects/MDAE_effects.txt"
overlay=$(mktemp -d "$PWD/overlay.XXXXXX")
trap 'rm -rf "$overlay"' EXIT
mkdir -p "$overlay/common"
cp -r ../md203/common/{buildings,country_tags,decisions,dynamic_modifiers,game_rules,ideas,ideologies,national_focus,scripted_effects,scripted_triggers,technologies} "$overlay/common/"
mkdir -p "$overlay/history"
cp -r ../md203/history/states "$overlay/history/"
cp -r "$mod"/{common,events,localisation} "$overlay/"
export DOTNET_ROLL_FORWARD=Major
# The CLI returns a nonzero exit status for findings. Require a fresh, readable report.
dotnet clipkg/tools/net9.0/any/CWToolsCLI.dll --game hoi4 --directory "$overlay" \
  --cachefile "$PWD/cache/hoi4.cwv.bz2" --cachetype metadata --rulespath "$PWD/config/Config" \
  --scope mods validate --reporttype json --outputfile "$overlay/report.json" --languages english all > "$out.log" 2>&1 || test -s "$overlay/report.json"
python3 -c 'import json,sys; assert json.load(open(sys.argv[1]))["files"]' "$overlay/report.json"
mv "$overlay/report.json" "$out.json"
