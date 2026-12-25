# Canon PIXMA on Chromebook and Linux

Print to Canon PIXMA USB printers that have no official ChromeOS support.

- **Chromebook:** driver files (PPDs). Confirmed on the E410, with [untested files for about 100
  related models](#other-canon-models-untested).
- **Linux:** a setup script for E-series printers.

On Linux this is not a new driver: [Gutenprint](https://gimp-print.sourceforge.io/) (printing) and
[SANE](http://www.sane-project.org/) (scanning) already support many of these printers.
The scripts detect your model, install those packages and set up the printer.

## Install on Linux

```sh
git clone https://github.com/zaidzaihan/canon-pixma-chromebook
cd canon-pixma-chromebook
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
- E410 ChromeOS PPD: version 0.2 prints A4 over USB from a real Chromebook. Version 0.3 adds Letter;
  its A4 print data is identical to 0.2. Letter was checked against Gutenprint's output but not yet
  printed on paper. Version 0.1 fails with "filter failed".
- Other models, including everything in `chromeos/untested`, Debian/Ubuntu and Fedora: untested.

Reports are welcome. Please open an issue with your model, system and what happened.

## Chromebook

[`chromeos/Canon-E410-ChromeOS.ppd`](chromeos/Canon-E410-ChromeOS.ppd) is for printing to
an E410 over USB without Gutenprint, which ChromeOS does not include.

1. Copy the PPD to the Chromebook and plug the printer in.
2. Add the printer in ChromeOS settings and choose to specify your own PPD.
3. Select the file, choose the paper size you loaded (A4 or Letter), and print one page. If it prints garbage, turn the printer off.

Limits: A4 or Letter, plain paper, 600 dpi. A4 is the default, so choose Letter when printing if you use it.

### Other Canon models (untested)

**None of these have been tried on a real printer.** They could print garbage and waste ink and paper.
Print one page first and be ready to turn the printer off.

Gutenprint uses the same ink layout for these models as for the E410, with different page settings.
Each file was checked against Gutenprint's output for its family: the start, setup and end commands
and the page length match.

| File | Models |
|---|---|
| [`Canon-E400-family.ppd`](chromeos/untested/Canon-E400-family.ppd) | E400, E401, E404, E408, E409, E414, E417, E418 |
| [`Canon-E3100-TS3100-family.ppd`](chromeos/untested/Canon-E3100-TS3100-family.ppd) | E3100, E3170, E3190, E3195, TS3100, TS3110, TS3120, TS3130, TS3130S, TS3140, TS3150, TS3160, TS3170, TS3190, TS3195 |
| [`Canon-MG2400-MG2500-family.ppd`](chromeos/untested/Canon-MG2400-MG2500-family.ppd) | MG2400, MG2410, MG2420, MG2440, MG2450, MG2460, MG2470, MG2490, MG2500, MG2510, MG2520, MG2522, MG2525, MG2540, MG2540S, MG2545S, MG2550, MG2550S, MG2555S, MG2560, MG2570, MG2570S, MG2580, MG2580S, MG2590, P200 |
| [`Canon-iP2800-family.ppd`](chromeos/untested/Canon-iP2800-family.ppd) | iP2800, iP2810, iP2820, iP2840, iP2850, iP2870, iP2872, iP2880, iP2890, iP2899 |
| [`Canon-MP230-family.ppd`](chromeos/untested/Canon-MP230-family.ppd) | MP230, MP236, MP237 |
| [`Canon-iP2700-MP250-MX340-family.ppd`](chromeos/untested/Canon-iP2700-MP250-MX340-family.ppd) | MP250, MP252, MP258, MP259, MP270, MP272, MP276, MP280, MP282, MP287, MP288, MP490, MP492, MP493, MP495, MP496, MP497, MP498, MP499, MX340, MX347, MX348, MX350, MX357, MX358, MX360, MX366, MX368, MX410, MX416, MX418, MX420, MX426, MX428, iP2700, iP2701, iP2702, iP2740, iP2760, iP2770, iP2772, iP2780, iP2788 |

If you try one, please [send a report](../../issues/new?template=printer-report.yml), whether it works
or not. If ChromeOS already lists your exact model, use that instead.

**How it works.** ChromeOS lets a PPD run a few commands through `foomatic-rip`, including
Ghostscript. The first Ghostscript renders the page as CMYK dots, and the second runs a small
PostScript program that packs them into the printer's format. That format was worked out by decoding
Gutenprint's output. ChromeOS's own Canon filter, `pwgtocanonij`, sends PWG Raster, and the E410
reports no support for it.

To rebuild all the PPDs from `chromeos/src`:

```sh
python3 chromeos/src/make_ppd.py
```

## License

[MIT](LICENSE), for the scripts. Not affiliated with Canon. No Canon software is included.
