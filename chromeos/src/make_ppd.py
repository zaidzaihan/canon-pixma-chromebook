#!/usr/bin/env python3
"""Build the self-contained ChromeOS PPDs for every printer family in families.json."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
def esc(s):
    assert "'" not in s and '\\' not in s and '&' not in s
    return s.replace('%', '%%').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
rd = lambda f: open(os.path.join(here, f)).read().strip()
wrap = lambda h: '\n'.join(h[i:i + 160] for i in range(0, len(h), 160))
# 'g\s' runs gs, but stops foomatic-rip adding -sstdout, which ChromeOS's foomatic_shell rejects.
gs1 = r'g\s -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=cups -dcupsColorSpace=6 -r600 -sPAPERSIZE=a4 -dUseFastColor=true -sOutputFile=- -_'
gs2 = r'g\s -q -dSAFER -dNODISPLAY -sOutputFile=- -_'

for key, fam in json.load(open(os.path.join(here, 'families.json'))).items():
    title = fam['title']
    tested = key == 'E410'
    status = 'Confirmed on a Chromebook.' if tested else 'UNTESTED on real printers.'
    pc = 'CANE410.PPD' if tested else 'CANONFAM.PPD'
    devid = '*1284DeviceID: "MFG:Canon;MDL:E410 series;"\n' if tested else ''
    pages = fam['pages']
    # printable area: starts 9 pt from the left and 10 pt from the top
    bottom = {n: h - 10 - pages[n]['bands'] * 8 * 72 // 600 for n, h in (('A4', 842), ('Letter', 792))}
    conv = rd('convert.ps').replace('@INIT@', wrap(fam['init']))
    for n, p in pages.items():
        conv = conv.replace(f'@SETUP{n.upper()}@', wrap(p['setup'])).replace(f'@BAND{n.upper()}@', str(p['bands'] - 1))
    cmd = f"(echo '{esc(rd('render.ps'))}\n'; cat) | {gs1} | (echo '{esc(conv)}'; cat) | {gs2}"
    ppd = f'''*PPD-Adobe: "4.3"
*% {title} for ChromeOS. {status} MIT licensed.
*FormatVersion: "4.3"
*FileVersion: "0.3"
*LanguageVersion: English
*LanguageEncoding: ISOLatin1
*PCFileName: "{pc}"
*Manufacturer: "Canon"
*Product: "({title[6:]})"
*ModelName: "{title}"
*ShortNickName: "{title}"
*NickName: "{title}, self-contained foomatic"
{devid}*PSVersion: "(3010.000) 0"
*LanguageLevel: "3"
*ColorDevice: True
*DefaultColorSpace: RGB
*FileSystem: False
*Throughput: "1"
*LandscapeOrientation: Plus90
*TTRasterizer: Type42
*cupsVersion: 1.0
*cupsManualCopies: True
*cupsFilter: "application/vnd.cups-postscript 100 foomatic-rip"
*cupsFilter: "application/vnd.cups-pdf 0 foomatic-rip"
*FoomaticIDs: Canon-{key} {key.lower()}-gs
*FoomaticRIPCommandLine: "{cmd}"
*End
*OpenUI *PageSize/Page Size: PickOne
*OrderDependency: 10 AnySetup *PageSize
*DefaultPageSize: A4
*PageSize A4/A4: "<</PageSize[595 842]/ImagingBBox null>>setpagedevice"
*PageSize Letter/Letter: "<</PageSize[612 792]/ImagingBBox null>>setpagedevice"
*CloseUI: *PageSize
*OpenUI *PageRegion/Page Region: PickOne
*OrderDependency: 10 AnySetup *PageRegion
*DefaultPageRegion: A4
*PageRegion A4/A4: "<</PageSize[595 842]/ImagingBBox null>>setpagedevice"
*PageRegion Letter/Letter: "<</PageSize[612 792]/ImagingBBox null>>setpagedevice"
*CloseUI: *PageRegion
*DefaultImageableArea: A4
*ImageableArea A4/A4: "9 {bottom['A4']} 584 832"
*ImageableArea Letter/Letter: "9 {bottom['Letter']} 601 782"
*DefaultPaperDimension: A4
*PaperDimension A4/A4: "595 842"
*PaperDimension Letter/Letter: "612 792"
*DefaultFont: Courier
*Font Courier: Standard "(001.000)" Standard ROM
'''
    out = os.path.join(here, '..', fam['file'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(ppd)
    assert max(map(len, ppd.split('\n'))) <= 255, 'PPD line too long'
    print(fam['file'])
