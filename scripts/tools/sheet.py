import sys, os, subprocess, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageOps
import pillow_heif; pillow_heif.register_heif_opener()
out_dir, sheet_path = sys.argv[1], sys.argv[2]
pairs = [l.split() for l in sys.stdin.read().strip().splitlines()]
os.makedirs(out_dir, exist_ok=True)
def get(p):
    fid, name = p
    path = os.path.join(out_dir, name)
    if not os.path.exists(path):
        subprocess.run(["curl","-sL","-o",path,f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"])
    try:
        im = ImageOps.exif_transpose(Image.open(path)); im.thumbnail((300,300)); return name, im.convert("RGB")
    except Exception as e:
        return name, None
with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(get, pairs))
cols=6; W=300; H=330
rows=(len(res)+cols-1)//cols
sheet=Image.new("RGB",(cols*W,rows*H),"white"); d=ImageDraw.Draw(sheet)
for i,(n,im) in enumerate(res):
    x=(i%cols)*W; y=(i//cols)*H
    if im: sheet.paste(im,(x+(W-im.width)//2,y))
    d.text((x+5,y+305),n,fill="black")
sheet.save(sheet_path,quality=80)
print(len(res), sum(1 for _,i in res if i is None), "failed")
