#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$0")"
current=$(tr -d '\r\n' <Preset.txt)
labels=("Performance   ·   1×  FSR" "Balanced   ·   1×  FSR + FXAA" "Quality   ·   2×  CAS" "Ultra   ·   3×")
names=(performance balanced quality ultra)
title="OpenCombas v15"
prompt="Choose graphics for the next launch. Current preset is $current."
if [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]] && command -v kdialog >/dev/null; then
  options=()
  for i in 0 1 2 3; do
    options+=("${names[i]}" "${labels[i]}")
  done
  pick=$(kdialog --title "$title" --default "$current" --menu "$prompt" "${options[@]}") || exit 0
elif [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]] && command -v zenity >/dev/null; then
  options=()
  for i in 0 1 2 3; do
    sel=FALSE
    if [[ $current == "${names[i]}" ]]; then sel=TRUE; fi
    options+=("$sel" "${names[i]}" "${labels[i]}")
  done
  pick=$(zenity --list --radiolist --title="$title" --text="$prompt" --width=530 --height=340 --column=Use --column=Preset --column=Rendering --print-column=2 "${options[@]}") || exit 0
else
  echo "$prompt"
  select label in "${labels[@]}" Cancel; do
    case "$REPLY" in
      [1-4]) pick=${names[REPLY-1]}; break ;;
      5) exit 0 ;;
    esac
  done
fi
case "${pick:-}" in
  performance|balanced|quality|ultra) ;;
  *) exit 1 ;;
esac
tmp=$(mktemp ./Preset.XXXXXXXX)
printf '%s\n' "$pick" > "$tmp"
mv -- "$tmp" Preset.txt
echo "Selected $pick for next launch."
