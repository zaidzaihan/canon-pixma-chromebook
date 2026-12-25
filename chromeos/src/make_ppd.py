#!/usr/bin/env python3
"""Build the self-contained ChromeOS PPD for the Canon E410 from the two PostScript programs."""
import sys
pre, conv, out = sys.argv[1:4]
def esc(s):
    assert "'" not in s and '\\' not in s and '&' not in s
    return s.replace('%', '%%').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
rd = lambda f: open(f).read().strip()
# 'g\s' runs gs, but stops foomatic-rip adding -sstdout, which ChromeOS's foomatic_shell rejects.
gs1 = r'g\s -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=cups -dcupsColorSpace=6 -r600 -sPAPERSIZE=a4 -dUseFastColor=true -sOutputFile=- -_'
gs2 = r'g\s -q -dSAFER -dNODISPLAY -sOutputFile=- -_'
cmd = f"(echo '{esc(rd(pre))}\n'; cat) | {gs1} | (echo '{esc(rd(conv))}'; cat) | {gs2}"
ppd = f'''*PPD-Adobe: "4.3"
*% Canon E410 series for ChromeOS. Experimental. MIT licensed.
*FormatVersion: "4.3"
*FileVersion: "0.2"
*LanguageVersion: English
*LanguageEncoding: ISOLatin1
*PCFileName: "CANE410.PPD"
*Manufacturer: "Canon"
*Product: "(E410 series)"
*ModelName: "Canon E410 series"
*ShortNickName: "Canon E410 series"
*NickName: "Canon E410 series, self-contained foomatic"
*1284DeviceID: "MFG:Canon;MDL:E410 series;"
*PSVersion: "(3010.000) 0"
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
*FoomaticIDs: Canon-E410 e410-gs
*FoomaticRIPCommandLine: "{cmd}"
*End
*OpenUI *PageSize/Page Size: PickOne
*OrderDependency: 10 AnySetup *PageSize
*DefaultPageSize: A4
*PageSize A4/A4: "<</PageSize[595 842]/ImagingBBox null>>setpagedevice"
*CloseUI: *PageSize
*OpenUI *PageRegion/Page Region: PickOne
*OrderDependency: 10 AnySetup *PageRegion
*DefaultPageRegion: A4
*PageRegion A4/A4: "<</PageSize[595 842]/ImagingBBox null>>setpagedevice"
*CloseUI: *PageRegion
*DefaultImageableArea: A4
*ImageableArea A4/A4: "9 46 584 832"
*DefaultPaperDimension: A4
*PaperDimension A4/A4: "595 842"
*DefaultFont: Courier
*Font Courier: Standard "(001.000)" Standard ROM
'''
open(out, 'w').write(ppd)
print('longest line', max(map(len, ppd.split('\n'))), 'size', len(ppd))
