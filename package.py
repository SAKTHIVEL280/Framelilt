from pathlib import Path
import zipfile,json
from PIL import Image
from PIL import ImageDraw
from io import BytesIO
def bundle(z,root,prefix=''):
    for f in Path(root).rglob('*'):
        if not f.is_file() or '__pycache__' in f.parts or ('build' in f.parts and f.suffix in ['.mp4','.txt']):continue
        z.write(f,prefix+f.as_posix())
for fname in ['framelilt.zip','framelilt-plugin.zip']:
    with zipfile.ZipFile(fname,'w',zipfile.ZIP_DEFLATED) as z:
        plugin=fname=='framelilt-plugin.zip'
        bundle(z,'framelilt','skills/' if plugin else '')
        if plugin:
            meta=dict(name='framelilt',description='Render kinetic software tutorials with narrated demonstrations',version='3.0.0-beta.5')
            z.writestr('.claude-plugin/plugin.json',json.dumps(meta))
            z.writestr('plugin.json',json.dumps(dict(meta,logo='icon.png')))
            bio=BytesIO()
            icon = Image.new("RGB", (512,512), "#17132d")
            draw = ImageDraw.Draw(icon)
            for x,y,h in [(80,208,96),(160,112,288),(240,160,192),(320,208,96),(400,232,48)]:
                draw.rounded_rectangle((x-12,y,x+36,y+h),24,fill="#bef784" if x==160 else "#f5f1ff")
            icon.save(bio,"PNG")
            z.writestr('icon.png',bio.getvalue())
    with zipfile.ZipFile(fname) as z:
        assert not z.testzip()
        print(fname,len(z.namelist()),Path(fname).stat().st_size)
