"""brender.py still F...   |  brender.py seg A B out.mp4"""
import bpy,sys,time
D='/tmp/claude-0/s/981847798832/scratchpad/'
bpy.ops.wm.open_mainfile(filepath=D+'yaksha-blender-kit-v2/yaksha-prashna.blend');s=bpy.context.scene
s.render.engine='CYCLES';c=s.cycles;c.samples=int(__import__('os').environ.get('SP','4'));c.use_denoising=False;c.max_bounces=0;c.transparent_max_bounces=12;c.use_adaptive_sampling=False;s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=1;s.render.use_sequencer=False
r=s.render.image_settings
def only(f):
  i=max(k for k,m in enumerate(sorted(s.timeline_markers,key=lambda m:m.frame)) if sorted(x.frame for x in s.timeline_markers)[k]<=f)+1
  s.frame_set(f)
  kill=[]
  for o in list(bpy.data.objects):
    if abs((o.parent or o).location.x-i*40)>18:kill.append(o)
  for o in kill:bpy.data.objects.remove(o)
  for m in list(s.timeline_markers):
    if m.camera is None:s.timeline_markers.remove(m)
  s.camera=bpy.data.objects[f'Camera {i:02d}']
if sys.argv[1]=='seg':
  s.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS';s.render.ffmpeg.audio_codec='NONE';s.render.ffmpeg.gopsize=12
  only(int(sys.argv[2]));s.frame_start,s.frame_end=int(sys.argv[2]),int(sys.argv[3]);s.render.filepath=sys.argv[4];bpy.ops.render.render(animation=True);sys.exit()
r.media_type='IMAGE';r.file_format='JPEG'
only(int(sys.argv[2]))
for f in map(int,sys.argv[2:]):
  t=time.time();s.frame_set(f);s.render.filepath=D+f'bt_{f:04d}.jpg';bpy.ops.render.render(write_still=True);print('T',f,round(time.time()-t,1),flush=True)
