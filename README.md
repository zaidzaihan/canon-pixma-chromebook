# Canon E-series on Linux

Setup scripts for Canon PIXMA E-series USB printers on Linux, with an experimental driver file (PPD) for the E410 on Chromebooks.

On Linux this is not a new driver: [Gutenprint](https://gimp-print.sourceforge.io/) (printing) and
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
  `install.sh`. Scanning is not confirmed yet.
- E410 ChromeOS PPD: its output, generated on Linux with `foomatic-rip`, printed on a real E410
  with clear, sharp text and colours. Version 0.1 failed on a Chromebook
  ("filter failed"). Version 0.2 fixes the cause, reproduced with ChromeOS's `foomatic_shell` and
  patched `foomatic-rip` built on Linux, but is not yet confirmed on a Chromebook.
- Other models, Debian/Ubuntu and Fedora: untested.

Reports are welcome. Please open an issue with your model, system and what happened.

## Chromebook (E410 only, experimental)

[`chromeos/Canon-E410-ChromeOS.ppd`](chromeos/Canon-E410-ChromeOS.ppd) is for printing over USB
without Gutenprint, which ChromeOS does not include.

1. Copy the PPD to the Chromebook and plug the printer in.
2. Add the printer in ChromeOS settings and choose to specify your own PPD.
3. Select the file and print one page. If it prints garbage, turn the printer off.

Limits: A4, plain paper, 600 dpi. Don't use it with other models; they may need different data.

**How it works.** ChromeOS lets a PPD run a few commands through `foomatic-rip`, including
Ghostscript. The first Ghostscript renders the page as CMYK dots, and the second runs a small
PostScript program that packs them into the E410's format. That format was worked out by decoding
Gutenprint's output. ChromeOS's own Canon filter, `pwgtocanonij`, sends PWG Raster, and the E410
reports no support for it.

To rebuild the PPD:

```sh
cd chromeos
python3 src/make_ppd.py src/render.ps src/convert.ps Canon-E410-ChromeOS.ppd
```

## License

[MIT](LICENSE), for the scripts. Not affiliated with Canon. No Canon software is included.
