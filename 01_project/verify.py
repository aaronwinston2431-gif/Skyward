"""SKYWARD · read-only inspection for Blender 4.5.18 LTS.
Run from the folder containing manifest.json:
blender -b --factory-startup --disable-autoexec --offline-mode --python-exit-code 19 -P 01_project/verify.py
The two project files are opened without executing embedded code. All changes stay in memory.
"""
from pathlib import Path
import csv, hashlib, json, struct
import bpy

ROOT = Path(__file__).resolve().parent.parent
CUTS = [(1,36),(37,72),(73,144),(145,192),(193,240)]

def digest(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def screen_files():
    doc = json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
    files = doc['files']
    seen = set()
    for item in files:
        path = (ROOT/item['path']).resolve()
        assert path.is_relative_to(ROOT) and path not in seen, item['path']
        assert path.stat().st_size == item['bytes'] and digest(path) == item['sha256'], item['path']
        seen.add(path)
    with (ROOT/'shotlist.csv').open(encoding='utf-8-sig',newline='') as fh:
        cuts = [(int(r['start']),int(r['end'])) for r in csv.DictReader(fh)]
    assert cuts == CUTS
    png = [p for p in seen if '04_render' in p.parts]
    assert len(png) == 240
    for i,(a,b) in enumerate(CUTS,1):
        for f in range(a,b+1):
            p = ROOT/'04_render'/f'S{i:02}'/f'{f:04}.png'
            assert p in seen
            with p.open('rb') as fp:
                header = fp.read(26)
                assert header[:8] == bytes.fromhex('89504e470d0a1a0a')
                assert struct.unpack('>IIBB',header[16:]) == (1280,720,16,2)
    print('SKYWARD inventory',len(files),'hashes OK | 240 RGB16 PNG | 5 shots')

def open_project(rel):
    p=ROOT/rel
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    r=s.render
    assert (s.frame_start,s.frame_end,s.frame_step)==(1,240,1)
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base)==(1280,720,100,24,1)
    assert r.filepath.startswith('//')
    assert not any(bpy.data.libraries)
    return s

def verify_scene():
    s = open_project('01_project/Skyward.blend')
    assert s.unit_settings.system=='METRIC' and abs(s.unit_settings.scale_length-1)<1e-6
    assert s.render.engine=='CYCLES' and s.view_settings.view_transform=='AgX'
    assert (s.render.image_settings.file_format,s.render.image_settings.color_depth)==('PNG','16')
    assert sorted((m.frame,m.camera.name) for m in s.timeline_markers if m.camera)==[(a,f'CAM.S{i:02}') for i,(a,b) in enumerate(CUTS,1)]
    objects=bpy.data.objects
    actor=objects['RIG.Cantor']
    ctrl=objects['CTRL.Skill']
    assert [ctrl[p] for p in ['trigger','fall','descent','duration','particles']]==[97,12,14,110,1]
    assert all(any(c.type=='IK' and c.target and not c.mute for c in actor.pose.bones['forearm.'+side].constraints) for side in 'RL')
    skin=[o for o in s.objects if o.type=='MESH' and o.vertex_groups and any(m.type=='ARMATURE' and m.object==actor for m in o.modifiers)]
    assert skin
    for x in ('Tip','Zenith','Rift','Ground','Grip.R','Grip.L'):
        assert 'SOCKET.'+x in objects
    def at(f):
        s.frame_set(f)
        bpy.context.view_layer.update()
        return bpy.context.evaluated_depsgraph_get()
    def points(n,g):
        ob=objects[n].evaluated_get(g)
        mesh=ob.to_mesh()
        try:
            return [(ob.matrix_world@v.co).z for v in mesh.vertices]
        finally:
            ob.to_mesh_clear()
    err=0.
    wrist=0.
    for i,(a,b) in enumerate(CUTS,1):
        for f in range(a,b+1):
            g=at(f)
            assert s.camera.name==f'CAM.S{i:02}'
            rig=actor.evaluated_get(g)
            for side in 'RL':
                hand=rig.matrix_world@rig.pose.bones['hand.'+side].head
                goal=objects['SOCKET.Grip.'+side].evaluated_get(g).matrix_world.translation
                err=max(err,(goal-hand).length)
                root=rig.matrix_world@rig.pose.bones['forearm.'+side].tail
                target=objects['SOCKET.Wrist.'+side].evaluated_get(g).matrix_world.translation
                wrist=max(wrist,(root-target).length)
    assert max(err,wrist)<.002,(err,wrist)
    print('SKYWARD wrists 480 checks | max %.3f mm'%(1000*wrist))
    print('SKYWARD rig',len(actor.data.bones),'bones |',len(skin),'skin meshes | 480 grip checks | max %.3f mm'%(1000*err))
    def events(delay):
        heights=[]
        for base in [96,97,103,109]:
            g=at(base+delay)
            z=points('FX.Core',g)
            if base==96:
                assert not z
                continue
            heights.append(min(z))
            if base==109:
                tip=objects['SOCKET.Tip'].evaluated_get(g).matrix_world.translation
                assert abs(tip.z-min(z))<.02
        assert heights[0]>heights[1]>heights[2]
        assert not points('FX.Ground',at(122+delay))
        assert points('FX.Ground',at(123+delay))
        return ' > '.join(f'{z:.3f}' for z in heights)
    print('SKYWARD core 97/103/109 m',events(0),'| ground starts 123')
    saved=(ctrl['trigger'],ctrl['particles'])
    try:
        ctrl['trigger']=type(saved[0])(103)
        ctrl.update_tag()
        print('SKYWARD core 103/109/115 m',events(6),'| ground starts 129')
        ctrl['trigger']=saved[0]
        ctrl.update_tag()
        g=at(150)
        groups=('FX.Shards','FX.ShardsBlue','FX.ShardsSky')
        counts=[len(points(n,g)) for n in groups]
        count=sum(counts)
        core=points('FX.Core',g)
        ctrl['particles']=type(saved[1])(0)
        ctrl.update_tag()
        at(149)
        g=at(150)
        off=[len(points(n,g)) for n in groups]
        assert all(counts) and not any(off) and core and core==points('FX.Core',g)
        print('SKYWARD shards at 150',count,'to 0 | core preserved')
    finally:
        ctrl['trigger'],ctrl['particles']=saved
        ctrl.update_tag()
        at(1)

def verify_edit():
    s=open_project('05_edit/Assembly.blend')
    assert s.render.use_sequencer and s.view_settings.view_transform=='Standard'
    strips=sorted(s.sequence_editor.strips,key=lambda t:t.frame_final_start)
    assert len(strips)==len(CUTS)
    for i,((a,b),u) in enumerate(zip(CUTS,strips),1):
        assert (u.type,u.frame_final_start,u.frame_final_end,u.channel,u.mute)==('IMAGE',a,b+1,1,False)
        assert u.directory.startswith('//')
        path=Path(bpy.path.abspath(u.directory)).resolve()
        assert path==ROOT/'04_render'/f'S{i:02}'
        assert [x.filename for x in u.elements]==[f'{f:04}.png' for f in range(a,b+1)]
        assert all((path/x.filename).is_file() for x in u.elements)
    print('SKYWARD edit 5 strips | 240 relative image links OK | 1280x720 24 fps 10.000 s')

print('SKYWARD Blender',bpy.app.version_string)
screen_files()
verify_scene()
verify_edit()
print('SKYWARD checks complete')
