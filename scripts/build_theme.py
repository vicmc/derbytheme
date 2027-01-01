#!/usr/bin/env python3
"""Build a PS4 static-theme workspace from the uploaded wallpaper.

Creates Image0, theme.xml, PARAM.SFO, a GP4 project and a ZIP artifact.
It deliberately does not claim to create a final PKG: that requires the
compatible PS4 Publishing Tools toolchain, which is not redistributed here.
"""
from pathlib import Path
from datetime import datetime
import json, struct, zipfile, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUT = ROOT / "dist"
NAME = "DERBY GAME CENTER"
TITLE_ID = "CUSA00000"
CONTENT_ID = "UP9000-CUSA00000_00-DERBYTHEME000002"
GOLD = (255, 195, 40, 255)
PALE_GOLD = (255, 225, 135, 255)
BLUE = (0, 155, 255, 255)
PURPLE = (180, 45, 255, 255)

CONTENT = {
    "browser": "globe", "disc": "disc", "discoverlay": "star",
    "folder": "folder", "gallery": "gallery", "library": "books",
    "livefromps": "broadcast", "shareplay": "share", "tvvideo": "tv",
    "usbmusic": "usb",
}
FUNCTION = {
    "community": "community", "event": "calendar", "friend": "friend",
    "message": "message", "notification": "bell", "party": "party",
    "power": "power", "setting": "gear", "trophy": "trophy",
}

def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def sfo_string(value, max_len):
    raw = value.encode("utf-8")
    return raw[:max_len-1].ljust(max_len-1, b"\0") + b"\0"

def make_sfo():
    entries = {
        "ATTRIBUTE": (0x0404, 0, 4),
        "CATEGORY": (0x0204, "ac", 4),
        "CONTENT_ID": (0x0204, CONTENT_ID, 48),
        "FORMAT": (0x0204, "obs", 4),
        "PROVIDER": (0x0204, NAME, 128),
        "PROVIDER_00": (0x0204, NAME, 128),
        "TITLE": (0x0204, NAME, 128),
        "TITLE_ID": (0x0204, TITLE_ID, 12),
        "VERSION": (0x0204, "01.00", 8),
        "CONTENT_VER": (0x0204, "01.00", 8),
        "IRO_TAG": (0x0404, 2, 4),
        "PUBTOOLINFO": (0x0204, "c_date=" + datetime.now().strftime("%Y%m%d"), 512),
    }
    keys, data, index = bytearray(), bytearray(), []
    for key, (fmt, value, max_len) in sorted(entries.items()):
        key_off = len(keys)
        keys += key.encode() + b"\0"
        if fmt == 0x0404:
            raw = struct.pack("<I", int(value)); used = 4
        else:
            raw = sfo_string(str(value), max_len); used = min(len(str(value).encode()) + 1, max_len)
        data_off = len(data)
        index.append((key_off, fmt, used, max(max_len, len(raw)), data_off))
        data += raw
        while len(data) % 4: data += b"\0"
    key_start = 0x14 + len(index) * 0x10
    data_start = (key_start + len(keys) + 3) & ~3
    out = bytearray(struct.pack("<4sIIII", b"\0PSF", 0x00000101, key_start, data_start, len(index)))
    for row in index: out += struct.pack("<HHIII", *row)
    out += keys
    while len(out) < data_start: out += b"\0"
    return bytes(out + data)

def icon_art(kind, size):
    scale = size / 128
    canvas = Image.new("RGBA", (size, size), (0,0,0,0))
    def xy(v): return int(round(v*scale))
    # blurred halo behind crisp gold line art
    glow = Image.new("RGBA", canvas.size, (0,0,0,0))
    gd = ImageDraw.Draw(glow)
    d = ImageDraw.Draw(canvas)
    w = max(2, xy(4))
    def line(points, fill=GOLD, width=4):
        pts=[(xy(x),xy(y)) for x,y in points]
        gd.line(pts, fill=(255,175,25,210), width=xy(width)+5, joint="curve")
        d.line(pts, fill=fill, width=xy(width), joint="curve")
    def ellipse(box, fill=None, outline=GOLD, width=4):
        b=tuple(xy(x) for x in box)
        gd.ellipse(b, outline=(255,175,25,210), width=xy(width)+5)
        d.ellipse(b, fill=fill, outline=outline, width=xy(width))
    def rect(box, radius=8, fill=None, outline=GOLD, width=4):
        b=tuple(xy(x) for x in box)
        gd.rounded_rectangle(b, radius=xy(radius), outline=(255,175,25,210), width=xy(width)+5)
        d.rounded_rectangle(b, radius=xy(radius), fill=fill, outline=outline, width=xy(width))
    if kind == "globe":
        ellipse((23,23,105,105)); ellipse((44,23,84,105), width=3)
        line([(25,64),(103,64)], width=3); line([(34,42),(94,42)], width=2); line([(34,86),(94,86)], width=2)
    elif kind == "disc":
        ellipse((19,19,109,109)); ellipse((48,48,80,80), width=3); ellipse((59,59,69,69), fill=GOLD, width=2)
    elif kind == "star":
        pts=[]
        for i in range(10):
            a=-math.pi/2+i*math.pi/5; r=43 if i%2==0 else 19
            pts.append((64+math.cos(a)*r,64+math.sin(a)*r))
        line(pts+[pts[0]], width=4)
    elif kind == "folder":
        line([(16,42),(16,28),(53,28),(64,40),(111,40),(111,98),(16,98),(16,42)], width=5)
    elif kind == "gallery":
        rect((17,23,111,105),10); ellipse((76,36,93,53), width=3)
        line([(24,93),(49,65),(66,82),(82,64),(105,91)], width=5)
    elif kind == "books":
        rect((19,27,42,102),3); rect((52,20,76,102),3); rect((86,32,109,102),3)
        line([(24,40),(37,40)], width=2); line([(57,34),(71,34)], width=2)
    elif kind == "broadcast":
        ellipse((53,53,75,75), fill=GOLD, width=2)
        line([(40,40),(31,31),(23,31)], width=4); line([(88,40),(97,31),(105,31)], width=4)
        line([(40,88),(31,97),(23,97)], width=4); line([(88,88),(97,97),(105,97)], width=4)
        ellipse((34,34,94,94), width=3)
    elif kind == "share":
        ellipse((50,17,78,45), width=4); ellipse((19,68,47,96), width=4); ellipse((81,68,109,96), width=4)
        line([(57,48),(36,66)], width=5); line([(71,48),(92,66)], width=5); line([(47,82),(81,82)], width=4)
    elif kind == "tv":
        rect((14,24,114,91),8); line([(43,108),(85,108)], width=5); line([(64,91),(64,108)], width=5)
        line([(35,43),(57,59),(35,75)], width=4); line([(75,43),(94,59),(75,75)], width=4)
    elif kind == "usb":
        line([(64,104),(64,30)], width=5); line([(64,30),(52,43)], width=4); line([(64,30),(76,43)], width=4)
        line([(64,64),(37,64),(37,49)], width=4); rect((28,32,46,49),3)
        line([(64,79),(88,79)], width=4); ellipse((85,72,99,86), width=3); line([(64,104),(54,94)], width=4)
    elif kind == "community":
        ellipse((50,20,78,48)); ellipse((17,35,41,59), width=3); ellipse((87,35,111,59), width=3)
        line([(32,100),(32,83),(46,65),(82,65),(96,83),(96,100)], width=5)
    elif kind == "calendar":
        rect((18,24,110,106),8); line([(18,48),(110,48)], width=4)
        line([(42,15),(42,35)], width=5); line([(86,15),(86,35)], width=5)
        for x,y in [(39,64),(64,64),(89,64),(39,87),(64,87),(89,87)]: ellipse((x-3,y-3,x+3,y+3), fill=GOLD, width=2)
    elif kind == "friend":
        ellipse((47,16,81,50)); line([(24,108),(24,90),(40,67),(88,67),(104,90),(104,108)], width=5)
    elif kind == "message":
        rect((15,22,113,91),12); line([(35,91),(28,108),(58,91)], width=5)
        for x in (43,64,85): ellipse((x-3,53,x+3,59), fill=GOLD, width=2)
    elif kind == "bell":
        line([(30,87),(98,87),(88,75),(85,48),(75,31),(64,25),(53,31),(43,48),(40,75),(30,87)], width=5)
        ellipse((57,94,71,108), fill=GOLD, width=2)
    elif kind == "party":
        rect((17,35,111,96),12); line([(34,52),(34,80)], width=5); line([(20,66),(48,66)], width=5)
        ellipse((76,52,87,63), fill=GOLD, width=2); ellipse((93,70,104,81), fill=GOLD, width=2)
    elif kind == "power":
        d.arc((xy(24),xy(24),xy(104),xy(104)), start=45, end=315, fill=GOLD, width=xy(7))
        gd.arc((xy(24),xy(24),xy(104),xy(104)), start=45, end=315, fill=(255,175,25,210), width=xy(12))
        line([(64,15),(64,66)], width=7)
    elif kind == "gear":
        ellipse((40,40,88,88), width=6); ellipse((55,55,73,73), width=4)
        for a in range(0,360,45):
            rad=math.radians(a); x1=64+math.cos(rad)*28; y1=64+math.sin(rad)*28
            x2=64+math.cos(rad)*47; y2=64+math.sin(rad)*47
            line([(x1,y1),(x2,y2)], width=8)
    elif kind == "trophy":
        line([(35,24),(93,24),(89,65),(77,80),(51,80),(39,65),(35,24)], width=5)
        line([(35,36),(17,36),(19,57),(40,68)], width=4); line([(93,36),(111,36),(109,57),(88,68)], width=4)
        line([(64,80),(64,100)], width=5); line([(43,105),(85,105)], width=5)
    else:
        ellipse((22,22,106,106)); line([(40,64),(88,64)])
    # halo is restrained and stays behind the crisp icon strokes
    glow = glow.filter(ImageFilter.GaussianBlur(xy(5)))
    canvas = Image.alpha_composite(glow, canvas)
    # add tiny cyan/violet accent pinpoints for the Derby palette
    accent = ImageDraw.Draw(canvas)
    r=xy(3)
    accent.ellipse((xy(99)-r,xy(19)-r,xy(99)+r,xy(19)+r), fill=BLUE)
    accent.ellipse((xy(27)-r,xy(109)-r,xy(27)+r,xy(109)+r), fill=PURPLE)
    return canvas

def main():
    OUT.mkdir(exist_ok=True)
    wallpaper_files = [p for p in ASSETS.glob("*") if p.is_file() and p.suffix.lower() in (".png",".jpg",".jpeg") and p.name != ".gitkeep"]
    if not wallpaper_files:
        raise SystemExit("No wallpaper found in assets/. Upload your original image there first.")
    wallpaper = sorted(wallpaper_files, key=lambda p:p.stat().st_size, reverse=True)[0]
    with Image.open(wallpaper) as im:
        im.load()
        # Fit 16:9 without cropping. If a source is slightly off-ratio, letterbox on a dark navy canvas.
        src = im.convert("RGB")
        target_ratio = 16/9
        if abs(src.width/src.height-target_ratio) > 0.002:
            scale = min(1920/src.width,1080/src.height)
            resized = src.resize((round(src.width*scale),round(src.height*scale)),Image.Resampling.LANCZOS)
            bg = Image.new("RGB",(1920,1080),(3,5,24))
            bg.paste(resized,((1920-resized.width)//2,(1080-resized.height)//2))
        else:
            bg = src.resize((1920,1080),Image.Resampling.LANCZOS)
    root = OUT / "DERBY_GAME_CENTER_PS4"
    if root.exists():
        import shutil; shutil.rmtree(root)
    image0 = root / "Image0"
    (image0/"texture/background").mkdir(parents=True)
    (image0/"texture/content_icon").mkdir(parents=True)
    (image0/"texture/function_icon").mkdir(parents=True)
    (image0/"sce_sys").mkdir(parents=True)
    (image0/"sound").mkdir(parents=True)
    bg.save(image0/"texture/background/homescreen.png", "PNG", optimize=True)
    bg.save(image0/"texture/background/functionscreen.png", "PNG", optimize=True)
    # Static PS4 themes also use the dedicated top function-area background strip.
    bg.crop((0, 0, 1920, 164)).save(image0/"texture/background/functionareabar.png", "PNG", optimize=True)
    bg.resize((740,416),Image.Resampling.LANCZOS).save(image0/"texture/preview.png","PNG",optimize=True)
    bg.resize((512,512),Image.Resampling.LANCZOS).save(image0/"sce_sys/icon0.png","PNG",optimize=True)
    bg.save(image0/"sce_sys/pic1.png","PNG",optimize=True)
    for slot,kind in CONTENT.items():
        icon_art(kind,512).save(image0/f"texture/content_icon/{slot}.png","PNG",optimize=True)
    for slot,kind in FUNCTION.items():
        icon_art(kind,128).save(image0/f"texture/function_icon/{slot}.png","PNG",optimize=True)
        icon_art(kind,152).save(image0/f"texture/function_icon/{slot}_glow.png","PNG",optimize=True)
    theme = ET.Element("theme")
    values = [
        ("format-version","4.0"),("themecolor","5"),("label","DERBY-GAME-CENTER"),
        ("fontcolor","#FFFFFFFF"),("fontshadowcolor","#B0000000"),
        ("focuscolor","#FFFFC52A"),("homescreen-dimmer","#00FFFFFF"),
        ("functionscreen-dimmer","#00FFFFFF"),("titlename-dimmer","#00FFFFFF"),
        ("homebgm-enable","False"),
    ]
    for key,val in values: ET.SubElement(theme,key).text=val
    ET.indent(theme,space="  ")
    (image0/"theme.xml").write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(theme,encoding="utf-8"))
    (image0/"sce_sys/param.sfo").write_bytes(make_sfo())
    gp4 = root/"DERBY_GAME_CENTER.gp4"
    project = ET.Element("psproject",{"fmt":"gp4","version":"1000"})
    volume=ET.SubElement(project,"volume")
    ET.SubElement(volume,"volume_type").text="pkg_ps4_theme"
    ET.SubElement(volume,"volume_id").text=""
    ET.SubElement(volume,"volume_ts").text=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ET.SubElement(volume,"package",{"content_id":CONTENT_ID,"passcode":"0"*32,"title_id":TITLE_ID,"title":NAME,"version":"01.00"})
    files=ET.SubElement(project,"files",{"img_no":"0"})
    for p in sorted(image0.rglob("*")):
        if p.is_file():
            ET.SubElement(files,"file",{"targ_path":p.relative_to(image0).as_posix(),"orig_path":p.relative_to(image0).as_posix()})
    dirs={}
    for p in sorted(image0.rglob("*")):
        if p.is_dir():
            node=dirs
            for part in p.relative_to(image0).parts: node=node.setdefault(part,{})
    def add_dirs(parent,node):
        for name,children in node.items():
            el=ET.SubElement(parent,"dir",{"targ_name":name})
            add_dirs(el,children)
    add_dirs(ET.SubElement(project,"rootdir"),dirs)
    ET.indent(project,space="  ")
    gp4.write_bytes(b'\xef\xbb\xbf'+b'<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'+ET.tostring(project,encoding="utf-8"))
    manifest={"name":NAME,"version":"01.00","author":NAME,"title_id":TITLE_ID,"content_id":CONTENT_ID,"theme_color":"Gold","wallpaper_source":str(wallpaper.relative_to(ROOT)),"package_type":"pkg_ps4_theme","final_pkg_built":False}
    (root/"project.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    (root/"BUILD_README.txt").write_text(
        "DERBY GAME CENTER PS4 STATIC THEME WORKSPACE\n\n"
        "The original uploaded wallpaper is used as the home and function background.\n"
        "Gold system color, white text, dark text shadow, gold focus highlight, custom gold-neon content/function icons.\n"
        "All generated PNG dimensions follow the PS4 Static Theme Studio 2.0 format.\n\n"
        "This artifact contains Image0, theme.xml, PARAM.SFO and a GP4 project.\n"
        "It is NOT a final .pkg. Build the GP4 with a compatible, authorized Orbis Publishing Tools installation.\n"
        "No proprietary Sony packaging binaries are bundled.\n",encoding="utf-8")
    zip_path=OUT/"DERBY_GAME_CENTER_PS4_THEME_WORKSPACE.zip"
    if zip_path.exists(): zip_path.unlink()
    with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as z:
        for p in root.rglob("*"):
            if p.is_file(): z.write(p,p.relative_to(OUT))
    print(f"Wallpaper source: {wallpaper}")
    print(f"Generated {len(CONTENT)} content icons and {len(FUNCTION)} function icons + glow variants.")
    print(f"Workspace: {root}")
    print(f"ZIP: {zip_path}")
    print("Final PKG: NOT BUILT (requires compatible PS4 Publishing Tools).")

if __name__=="__main__":
    import math
    main()
