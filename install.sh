#!/usr/bin/env bash
# Set up a Canon PIXMA E-series USB printer on Linux using Gutenprint (print) and SANE (scan).
set -euo pipefail

usage() {
  cat <<'U'
Usage: ./install.sh [--dry-run] [--model E410] [--no-packages]
  --dry-run       show the detected printer and driver, change nothing
  --model NAME    skip detection and use this series (e.g. E410)
  --no-packages   do not install packages, only set up the printer
Run as your normal user; sudo is used where needed.
U
}

die() { echo "error: $*" >&2; exit 1; }

dry=0 pkgs=1 model=
while [ $# -gt 0 ]; do
  case $1 in
    --dry-run) dry=1 ;;
    --no-packages) pkgs=0 ;;
    --model) [ $# -ge 2 ] || die "--model needs a value"; model=${2^^}; shift ;;
    -h|--help) usage; exit ;;
    *) usage >&2; exit 2 ;;
  esac
  shift
done

# Canon's USB vendor ID is 04a9; the product string looks like "E410 series".
detect_model() {
  local d p
  for d in "${SYSFS_USB:-/sys/bus/usb/devices}"/*; do
    [ "$(cat "$d/idVendor" 2>/dev/null)" = 04a9 ] || continue
    p=$(cat "$d/product" 2>/dev/null) || continue
    if [[ $p =~ (^|[[:space:]])(E[0-9]{3,4})([[:space:]]|$) ]]; then
      echo "${BASH_REMATCH[2]}"
      return
    fi
  done
  return 1
}

if [ -z "$model" ]; then
  model=$(detect_model) || die "no Canon E-series printer found on USB (is it on and plugged in?)"
fi

# Series that Gutenprint 5.3.5 has a driver for.
case $model in
  E400|E410|E460|E470|E480|E500|E510|E560|E600|E610|E3100) ;;
  E3300|E3400|E3600|E4200|E4500)
    die "$model: Gutenprint has no print driver for it. SANE can scan with it; for printing look at Canon's cnijfilter2." ;;
  *) die "$model is not a supported series (see README)" ;;
esac
driver="bjc-$model-series"
echo "Printer: Canon $model series"
echo "Driver:  Gutenprint $driver"
[ $dry = 0 ] || exit 0

if [ $pkgs = 1 ]; then
  if command -v pacman >/dev/null; then
    sudo pacman -S --needed cups cups-filters gutenprint sane simple-scan
  elif command -v apt-get >/dev/null; then
    sudo apt-get update
    sudo apt-get install -y cups printer-driver-gutenprint sane-utils simple-scan
  elif command -v dnf >/dev/null; then
    sudo dnf install -y cups gutenprint-cups sane-backends simple-scan
  else
    die "unknown package manager: install CUPS, Gutenprint and SANE, then rerun with --no-packages"
  fi
fi

sudo systemctl enable --now cups.service
for _ in {1..10}; do
  if LC_ALL=C lpstat -r 2>/dev/null | grep -q 'is running'; then break; fi
  sleep 1
done

uri=$(sudo lpinfo --include-schemes usb -v | awk -v m="$model" 'index($2, m) {u = $2} END {print u}')
[ -n "$uri" ] || die "CUPS cannot see the $model over USB (try unplugging it and plugging it back in)"
ppd=$(sudo lpinfo -m | awk -v d="://$driver/expert" 'index($1, d) {p = $1} END {print p}')
[ -n "$ppd" ] || die "the installed Gutenprint has no $driver entry; a newer version is needed"

sudo lpadmin -p "$model" -D "Canon $model" -v "$uri" -m "$ppd" -o PageSize=A4 -E
sudo lpadmin -d "$model"
echo "Done. Test it with: lp -d $model testpage.pdf"
