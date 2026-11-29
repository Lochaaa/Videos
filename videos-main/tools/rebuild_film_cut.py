# Rebuild every section (section_cut -> sfx_layer -> music_layer for S05) and assemble the next full cut.
# Usage (from the repo root): python3 tools/rebuild_film_cut.py <out.json>   (film: thirumangai-alvar; saved 2026-11-25)

import subprocess,re,json,sys
from pathlib import Path
ROOT=Path('/Users/srikanthsamudrala/Documents/Projects/video-ai'); C=ROOT/'films/thirumangai-alvar/cut'
def nxt(p):
    nums=[int(m.group(1)) for f in C.iterdir() if (m:=re.match(rf'^{p}-v(\d{{3}})(?:-edl\.json|-review\.mp4|\.mp4)$',f.name))]
    return f'v{max(nums,default=0)+1:03d}'
def run(cmd):
    r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
    out=(r.stdout+r.stderr)
    if r.returncode: print('FAIL',' '.join(cmd),out[-1500:],flush=True); sys.exit(1)
    return out
final=[]

for p in ['S01','S02','S03','S04','S05','S06','S07','S08','S09']:
    v=nxt(p); out=run(['python3','tools/section_cut.py','thirumangai-alvar',p,v])
    head=[l for l in out.splitlines() if f'{p}-{v}.mp4:' in l]; print('cut',p,v,head[:1],flush=True)
    e=json.load(open(C/f'{p}-{v}-edl.json')); bad=[(l['shot'],l.get('sync_err')) for l in e['narration'] if l.get('sync_err') is not None and abs(l['sync_err'])>0.1]
    if bad: print('  SYNC WARN',bad,flush=True)
    vs=nxt(p); run(['python3','tools/sfx_layer.py','thirumangai-alvar',f'{p}-{v}','--out-version',f'{p}-{vs}']); cur=f'{p}-{vs}'; print('  sfx ->',cur,flush=True)
    if p=='S05':
        out=run(['python3','tools/music_layer.py','thirumangai-alvar',cur]); cur=[l for l in out.splitlines() if l.startswith('-> ')][0][3:]; print('  music ->',cur,flush=True)
    final.append(cur)
print('FINAL',final,flush=True)
json.dump(final,open(sys.argv[1],'w'))

# assemble the full cut
import subprocess as sp2
full=next(f'v{n:03d}' for n in range(2,100) if not (C/f'v{n:03d}.mp4').exists())
lst=Path(sys.argv[1]).with_suffix('.concat.txt'); lr=Path(sys.argv[1]).with_suffix('.concatr.txt')
lst.write_text(''.join(f"file '{C}/{c}.mp4'\n" for c in final)); lr.write_text(''.join(f"file '{C}/{c}-review.mp4'\n" for c in final))
sp2.run(['ffmpeg','-v','error','-n','-f','concat','-safe','0','-i',str(lst),'-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',str(C/f'{full}.mp4')],check=True)
sp2.run(['ffmpeg','-v','error','-n','-f','concat','-safe','0','-i',str(lr),'-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(C/f'{full}-review.mp4')],check=True)
out={'film':'thirumangai-alvar','kind':'full','sections':[],'shots':[],'narration':[]}; off=0.0
for c in final:
    e=json.load(open(C/f'{c}-edl.json')); d=float(sp2.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(C/f'{c}.mp4')],capture_output=True,text=True).stdout)
    out['sections'].append({'cut':c,'start':round(off,3),'len':round(d,3)})
    for r in e['shots']:
        r=dict(r); r['start']=round(r['start']+off,4); r['section_cut']=c; out['shots'].append(r)
    for l in e.get('narration',[]):
        l=dict(l)
        if isinstance(l.get('at'),(int,float)): l['at']=round(l['at']+off,4)
        l['section_cut']=c; out['narration'].append(l)
    off+=d
out['total']=round(off,3); json.dump(out,open(C/f'{full}-edl.json','w'),indent=1,ensure_ascii=False)
print('FULL',full,round(off,2),'s',flush=True)
