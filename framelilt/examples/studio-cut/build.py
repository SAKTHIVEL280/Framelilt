"""FrameLilt project renderer. Place the skill beside this project or set FRAMELILT."""
from pathlib import Path
import sys, os, json, math, shutil, subprocess as sp
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent
K=Path(os.environ.get("FRAMELILT", P.parents[1] if (P.parents[1]/'SKILL.md').is_file() else P.parent/'framelilt')).resolve()
sys.path.insert(0,str(K/'scripts'))
import studio as s, sound, produce, review, art
from PIL import Image
import numpy as np
s.stage_frame=art.frame
B=P/'build'

def prep():
    B.mkdir(exist_ok=True)
    book=json.loads((P/'story.json').read_text())
    cfg=json.loads((P/'studio.json').read_text())
    for b in book:
        if "click_at" in b:
            hit=b["click_at"]
            b["cues"]=[[hit,"snap",.18,0],[hit,"key",.18,0]]
    produce.validate(P,book,cfg)
    if '--speak' in sys.argv:
        sound.edit([{k:v for k,v in b.items() if k!="lead"} for b in book],P,B)
        shutil.copyfile(B/'voice.wav',P/'dry.wav')
        shutil.copyfile(B/'timeline.json',P/'timing.json')
    timeline=json.loads((P/'timing.json').read_text())
    voice=sound.read(P/'dry.wav').copy()
    for b,bt in zip(book,timeline,strict=True):
        if bt['say']!=b['say']:raise ValueError('Narration changed. Run with --speak')
        b.update({k:bt[k] for k in ('frames','start','speech')})
        if 'lead' in b:
            i=b['start']*800; j=round(b['lead']*24000); z=round(b['speech']*24000)
            assert z+j<=b['frames']*800
            voice[i+j:i+j+z]=voice[i:i+z].copy()
            voice[i:i+j]=0
    sound.save(B/'voice.wav',voice)
    (B/'timeline.json').write_text(json.dumps(book,indent=2))
    produce.validate(P,book,cfg,True)
    sound.mix(B)
    # Pull the music down under the two isolated clicks.
    a=sound.read(B/'voice.wav')
    def stereo(name):
        return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',B/name,'-ac','2','-ar','24000','-f','f32le','-']),'<f4').reshape(-1,2)
    m=stereo('music.wav').copy(); effects=stereo('effects.wav')
    start=book[2]['start']/30; stop=book[3]['start']/30
    t=np.arange(len(a))/24000
    m*=np.interp(t,[0,.5,2, start-.4,start,stop-.18,stop+.25],[.36,.5,.91,.91,.105,.105,.92])[:,None]
    m*=np.interp(t,[book[6]['start']/30+d for d in (-.3,0,1.19,1.6)],[1,.1,.1,1])[:,None]
    # Keep the voice center clear while opening up the stereo bed.
    m+=.5*(m-m.mean(axis=1,keepdims=True))
    sound.save(B/'mix.wav',.886*np.tanh(a[:,None]*1.35+effects+m))
    return book

def render(book,proof):
    with ProcessPoolExecutor(max_workers=int(os.getenv('JOBS','5'))) as pool:
        out=list(pool.map(s.work,[(i,b,P,proof,"--resume" in sys.argv) for i,b in enumerate(book)]))
    if proof:
        sheet=Image.new('RGB',(216*5,384*math.ceil(len(book)/5)),'white')
        for i,pic in enumerate(out): sheet.paste(pic,(216*(i%5),384*(i//5)))
        sheet.save(P/'proof.jpg',quality=95)
        return
    (B/'stages.txt').write_text("".join(f"file '{v}'\n" for v in out))
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-i',B/'stages.txt','-i',B/'mix.wav','-c:v','copy','-bsf:v','setts=pts=round(PTS*TB*30)/(30*TB):dts=round(DTS*TB*30)/(30*TB)','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',P/'film.mp4'],check=True)
    review.review(P/'story.json')
    import covers
    covers.export(P)
    with (P/'captions.srt').open('w',encoding='utf-8') as f:
        for i,b in enumerate(book):
            lo=b['start']+round(30*b.get('lead',0))
            hi=min(b['start']+b['frames'],lo+math.ceil(30*b['speech'])+10)
            print(i+1,review.stamp(lo)+' --> '+review.stamp(hi),b['subtitle'],'',sep='\n',file=f)
if __name__=='__main__':
    book=prep()
    render(book,True)
    if '--proof' not in sys.argv: render(book,False)
