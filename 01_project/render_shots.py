"""Skyward · optional batch rendering. Blender 4.5.18 LTS.
Open Skyward.blend with the command in README.md. This script never saves the .blend.
Output goes into a new local folder named rerender, beside 01_project.
"""
import bpy
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
SCENE=bpy.context.scene
assert Path(bpy.data.filepath).resolve()==ROOT/'01_project'/'Skyward.blend'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert len(args)<=1
mode=(args or ['proof'])[0]
if mode=='proof':frames=[18,54,109,168,216]
elif mode=='all':frames=list(range(1,241))
else:frames=sorted({int(x) for x in mode.split(',')})
assert frames and 1<=min(frames)<=max(frames)<=240
assert (SCENE.frame_start,SCENE.frame_end)==(1,240)
assert SCENE.render.image_settings.color_depth=='16'
assert SCENE.render.image_settings.file_format=='PNG'
cuts=[(1,36),(37,72),(73,144),(145,192),(193,240)]
dest=ROOT/'rerender'
if dest.exists():raise FileExistsError('The rerender folder already exists. Move it first to keep both versions.')
dest.mkdir(exist_ok=False)
SCENE.render.use_stamp=False
SCENE.render.use_stamp_filename=False
SCENE.render.use_stamp_date=False
SCENE.render.use_persistent_data=True
for frame in frames:
    name=next(f'S{i:02}' for i,(a,b) in enumerate(cuts,1) if a<=frame<=b)
    SCENE.frame_set(frame)
    bpy.context.view_layer.update()
    assert SCENE.camera.name=='CAM.'+name
    folder=dest/'04_render'/name
    folder.mkdir(parents=True,exist_ok=True)
    file=folder/f'{frame:04}.png'
    SCENE.render.filepath=str(file)
    result=bpy.ops.render.render(write_still=True)
    assert result=={'FINISHED'} and file.exists()
    print('SKYWARD rendered',name,file.name,flush=True)
print('SKYWARD complete',len(frames),'frames',flush=True)
