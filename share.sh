#!/usr/bin/env bash
# Share a printer set up by install.sh with the local network (Chromebooks, phones, other PCs).
set -euo pipefail
die() { echo "error: $*" >&2; exit 1; }
[ $# -ge 1 ] && [ $# -le 2 ] || { echo "Usage: ./share.sh QUEUE [on|off]   (e.g. ./share.sh E410)" >&2; exit 2; }
queue=$1 mode=${2:-on}
lpstat -p "$queue" >/dev/null 2>&1 || die "no printer called $queue"

firewalld() { command -v firewall-cmd >/dev/null && sudo firewall-cmd --state >/dev/null 2>&1; }

case $mode in
  off)
    # Only this queue stops being shared; others and firewall rules may be in use.
    sudo lpadmin -p "$queue" -o printer-is-shared=false
    echo "$queue is no longer shared. The CUPS network listener and firewall rules were left as they are."
    echo "If you share nothing else: sudo cupsctl --no-share-printers"
    ;;
  on)
    sudo systemctl enable --now avahi-daemon.service cups.service
    sudo cupsctl --share-printers "ServerAlias=$(uname -n).local"
    sudo lpadmin -p "$queue" -o printer-is-shared=true
    if firewalld; then
      sudo firewall-cmd --permanent --add-service=ipp --add-service=mdns
      sudo firewall-cmd --reload
    else
      echo "If you use a firewall, allow TCP 631 (IPP) and UDP 5353 (mDNS) from your local network."
    fi
    ip=$(ip -4 route get 1.1.1.1 2>/dev/null | sed -n 's/.* src \([0-9.]*\).*/\1/p')
    echo "Address: ${ip:-(IP of this computer)}   Protocol: IPP   Queue: printers/$queue"
    ;;
  *) die "mode must be on or off" ;;
esac
