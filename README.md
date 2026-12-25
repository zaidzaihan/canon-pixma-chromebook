# Canon E-series on Linux

Setup scripts for Canon PIXMA E-series USB printers on Linux, with notes for Chromebooks.

This is not a new driver. [Gutenprint](https://gimp-print.sourceforge.io/) (printing) and
[SANE](http://www.sane-project.org/) (scanning) already support many of these printers.
The scripts detect your model, install those packages and set up the printer.

## Install

```sh
git clone https://github.com/zaidzaihan/canon-e-series-linux
cd canon-e-series-linux
./install.sh --dry-run   # show what was detected, change nothing
./install.sh
lp -d E410 testpage.pdf  # use your own model name
```

It uses `pacman`, `apt` or `dnf`. To scan, open Document Scanner (`simple-scan`).

**Arch:** if `pacman` reports 404 errors, your package database is out of date. Run a full
`sudo pacman -Syu` first; installing against newer libraries without upgrading can break things.

## Models

"Listed" means the driver has an entry for it, not that it was tested here.

| Series | Print (Gutenprint 5.3.5) | Scan (SANE 1.4.0) |
|---|---|---|
| E400, E410, E460, E470, E480 | Listed | Listed |
| E500, E510, E560, E600, E610 | Listed | Listed |
| E3100 | Listed | Listed |
| E3300, E3400, E3600, E4200, E4500 | No (try Canon's `cnijfilter2`) | Listed |

Older distro releases may ship a Gutenprint without some of these.

## Testing status

- E410 on Arch Linux: queue set up and a job completed in CUPS, using an earlier version of
  these scripts. Print quality and scanning are not confirmed yet.
- Other models, Debian/Ubuntu, Fedora and Chromebooks: untested.

Reports are welcome. Please open an issue with your model, distro and what happened.

## Chromebook

Both routes are untested.

**Through a Linux PC.** Set the printer up on the PC, then share it:

```sh
./share.sh E410
```

On the Chromebook, add a printer manually with the address, protocol and queue it prints. Both
devices must be on the same network and the PC must be on. This opens CUPS to your local network,
so don't use it on public Wi-Fi. `./share.sh E410 off` stops sharing that printer.

**Plugged into the Chromebook.** Turn on Linux in ChromeOS, allow the printer under
*Manage USB devices*, and run `./install.sh` in the Linux terminal. This prints from Linux apps.

If ChromeOS asks for a PPD file: a Gutenprint PPD also needs Gutenprint's converter program, which
ChromeOS may not include, so the printer can be added but still fail to print.

## License

[MIT](LICENSE), for the scripts. Not affiliated with Canon. No Canon software is included.
