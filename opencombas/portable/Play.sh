#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
root=$PWD
mode=0
case "${1:-offline}" in
  offline|--check) ;;
  online) mode=2 ;;
  *) echo "Usage: ./Play.sh [offline|online|--check] [performance|balanced|quality|ultra]"; exit 2 ;;
esac
game=${CHROMEHOUNDS_XEX:-"$root/Chromehounds/default.xex"}
if [[ ! -s $game && -z ${CHROMEHOUNDS_XEX:-} ]]; then
    game="$HOME/Downloads/opencombas_v15/Chromehounds/default.xex"
fi
[[ -s $game ]] || { echo "Set CHROMEHOUNDS_XEX to your default.xex path."; exit 1; }
game=$(realpath -- "$game")
for steam in "${STEAM_COMPAT_CLIENT_INSTALL_PATH:-}" "$HOME/.local/share/Steam" "$HOME/.steam/steam" "$HOME/.steam/root"; do
    if [[ -n $steam && -d $steam/steamapps ]]; then break; fi
done
proton=${PROTON_PATH:-"$steam/steamapps/common/Proton - Experimental/proton"}
exe="$root/xenia/xenia_canary_netplay.exe"
[[ -x $proton && -s $exe && -f xenia/portable.txt ]] || { echo "Missing Proton Experimental or portable v15 files."; exit 1; }
export STEAM_COMPAT_CLIENT_INSTALL_PATH="$steam" STEAM_COMPAT_DATA_PATH="$root/.proton" WINEDEBUG=-all
preset=$(tr -d '\r\n' < "$root/Preset.txt")
source "$root/Presets.sh" "${2:-${preset,,}}"
cache=$(tr -d '\r\n' < "$root/Cache.txt")
case "${cache,,}" in
  main) ;;
  trial) graphics+=(--cache_root=cache_trial) ;;
  *) echo "Set Cache.txt to main or trial."; exit 2 ;;
esac
if [[ $mode == 2 ]]; then graphics+=(--time_scalar=1.0 --framerate_limit=60); fi
args=("${graphics[@]}" "--network_mode=$mode" "--auto_check_updates=false" "Z:${game//\//\\}")
if [[ ${1:-} == --check ]]; then printf '%s\n' "$proton" "$exe" "${args[@]}"; exit 0; fi
exec 9>"$root/.playing"
flock -n 9 || { echo "v15 test is already running."; exit 1; }
if pgrep -fi '[/\\]xenia_(canary_netplay|selective|canary)[.]exe([[:space:]]|$)' >/dev/null; then
    echo "Please close the other Xenia session first."
    exit 1
fi
mkdir -p "$STEAM_COMPAT_DATA_PATH"
cd "$root/xenia"
exec "$proton" run "$exe" "${args[@]}"
