from pathlib import Path
import zipfile,json
def bundle(z,root,prefix=''):
    for f in Path(root).rglob('*'):
        if not f.is_file() or '__pycache__' in f.parts or ('build' in f.parts and f.suffix in ['.mp4','.txt']):continue
        z.write(f,prefix+f.as_posix())
for fname in ['framelilt.zip','framelilt-plugin.zip']:
    with zipfile.ZipFile(fname,'w',zipfile.ZIP_DEFLATED) as z:
        plugin=fname=='framelilt-plugin.zip'
        bundle(z,'framelilt','skills/' if plugin else '')
        if plugin:
            meta=dict(name='framelilt',description='Render kinetic software tutorials with narrated demonstrations',version='3.0.0-beta.8.1')
            z.writestr('.claude-plugin/plugin.json',json.dumps(meta))
            z.writestr('plugin.json',json.dumps(dict(meta,logo='icon.png')))
            z.write('framelilt/assets/framelilt.png','icon.png')
    with zipfile.ZipFile(fname) as z:
        assert not z.testzip()
        print(fname,len(z.namelist()),Path(fname).stat().st_size)
