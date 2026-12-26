"""Open the blend with Blender 4.4.0 and this file specified after --python.
Never saves the scene. Writes measurements only when --export is used.
"""
import bpy as B, sys, math, json, hashlib
from mathutils import Vector as V
from pathlib import Path
from collections import Counter
C=B.context;D=B.data;S=C.scene
P=Path(D.filepath)
report={'sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'blender':B.app.version_string}
o=D.objects;ctl=o['VANE | settings'];rig=o['VANE | rig']
bone=rig.pose.bones['Forearm.L'];head=rig.pose.bones['Head']
rotor=o['Sensor | rotor'];gimbal=o['Sensor | gimbal'];needle=o['Sensor | needle']
hand=o['Glove | palm.L'];tip=o['Sensor | needle tip']
cups=[o[f'Sensor | cup.{i}'] for i in range(3)]
def pos(obj):return obj.matrix_world.translation.copy()*1000
def forward(obj):return (obj.matrix_world.to_3x3() @ V((0,0,1))).normalized()
def update():
    ctl.update_tag();rig.update_tag();C.view_layer.update()
def angle(v):return math.degrees(math.atan2(v.x,-v.y))%360
def delta(a,b):return abs((a-b+180)%360-180)
def check(a,b,tol=.001):assert abs(a-b)<tol,(a,b)
def relcup(i):return pos(cups[i])-pos(rotor)
def heading():
    dp=pos(tip)-pos(needle)
    check(dp.y,0);check(dp.length,34)
    return math.degrees(math.atan2(dp.x,dp.z))
def settings(w,a):
    ctl['Wind']=float(w);ctl['Bearing']=float(a);update()
def bounds(ob):
    return [ob.matrix_world @ V(k)for k in ob.bound_box]
assert S.frame_start==S.frame_end==1 and len(D.actions)==0
assert len(D.libraries)==0 and not list(B.utils.blend_paths(absolute=True))
assert not [im for im in D.images if im.source in {'FILE','MOVIE','SEQUENCE','TILED'}]
assert all(f.filepath in ('<builtin>','') for f in D.fonts)
assert all(not t.use_module for t in D.texts)and len(D.texts)==1
assert len(D.cameras)==7 and len(D.armatures)==1 and len(rig.pose.bones)==20
assert all(len(b.material_slots)and b.active_material for b in S.objects if b.type in {'MESH','FONT','CURVE'})
assert ctl['Wind']==6 and ctl['Bearing']==28
update()
mods=Counter(m.type for a in o for m in a.modifiers)
keys=Counter(k.name for a in D.shape_keys for k in list(a.key_blocks)[1:])
links=[a for a in o if a.parent_type=='BONE'and a.parent==rig]
drivers=[d for x in list(o)+list(D.shape_keys) if x.animation_data for d in x.animation_data.drivers]
assert all(d.driver.is_valid and d.is_valid for d in drivers)
assert len(links)==14
assert keys=={'Smile':2,'Close.L':3,'Close.R':3}
assert len(cups)==3 and all(a.parent.parent==rotor for a in cups)
assert len(gimbal.constraints)==1 and gimbal.constraints[0].target==ctl
assert len([a for a in o if a.name.startswith('Dial | tick')])==49
assert len([a for a in o if a.name.startswith('Rotor | bowl')])==3
assert len([a for a in o if a.name.startswith('Glove | finger') or a.name.startswith('Glove | opposed thumb')])==10
stats={'objects':len(o),'meshes':len(D.meshes),'curves_with_fonts':len(D.curves),'materials':len(D.materials),
 'collections':len(D.collections),'armature_bones':len(rig.pose.bones),'bindings':len(links),
 'constraints':sum(len(a.constraints)for a in o),'drivers':len(drivers),'shape_targets':sum(keys.values()),
 'lights':len(D.lights),'cameras':len(D.cameras),'modifiers':dict(mods),
 'vertices':sum(len(a.vertices)for a in D.meshes),'polygons':sum(len(a.polygons)for a in D.meshes)}
report['structure']=stats
print('STRUCTURE',json.dumps(stats,sort_keys=True))
print('EXTERNAL 0 image files 0 linked libraries 0 font files')
assert (pos(hand)-V((312,-367,1117))).length<.01
for ob in o:
    if ob.name.startswith('Hood | shaped seam') or ob.name.startswith('Hood | retroreflector'):
        assert all(abs(q.x)<.12 and .06<q.y<.24 and 1.07<q.z<1.405 for q in bounds(ob)),(ob.name,bounds(ob))
frames=[];worst=0.;maxspin=0.
for degree in range(361):
    settings(6,degree)
    check(heading(),-67.5)
    rows=[]
    for i in range(3):
        q=relcup(i);gap=(q-relcup((i+1)%3)).length
        err=delta(angle(q),degree+120*i)
        worst=max(worst,abs(q.length-105),abs(gap-105*math.sqrt(3)),abs(q.z));maxspin=max(maxspin,err)
        rows.append([round(x,5)for x in q])
    frames.append(rows)
assert worst<.001 and maxspin<.001,(worst,maxspin)
print('PHASE 361 1083 max_mm %.7f max_degrees %.7f'%(worst,maxspin))
report['cups_mm']=frames
for d in (28,148,268):
    print('RED',d,*frames[d][0])
for i in range(3):
    assert (V(frames[28][i])-V(frames[148][(i-1)%3])).length<.001
    assert (V(frames[28][i])-V(frames[268][(i-2)%3])).length<.001
    assert (V(frames[28][i])-V(frames[148][i])).length>181
speed=[]
for i in range(97):
    w=i/4;settings(w,28)
    check(angle(relcup(0)),28)
    a=heading();check(a,-135+11.25*w)
    if i in [0,24,48,68,96]:print('DIAL',w,round(a,4))
    speed.append([w,round(a,6)])
report['dial_deg']=speed
settings(6,28)
moves=[];home=pos(hand);rot=pos(rotor);anchor=pos(o['Portrait | anchor'])
for d in range(-16,17):
    bone.rotation_euler.x=math.radians(d);update()
    x=pos(hand);p=pos(gimbal);q=pos(rotor)
    check((x-p).length,0)
    check((q-p-V((0,0,235))).length,0)
    check((pos(o['Portrait | anchor'])-anchor).length,0)
    check((forward(rotor)-V((0,0,1))).length,0)
    check(heading(),-67.5)
    check(angle(relcup(0)),28)
    moves.append([d]+[round(t,5) for t in x]+[round((x-home).length,6)])
    if d in (-16,0,10,16):print('POSE',*moves[-1])
assert 57<moves[26][-1]<65
report['grip_mm']=moves
bone.rotation_euler.x=0.
head.rotation_euler.y=math.radians(14);update()
check((pos(hand)-home).length,0)
assert (pos(o['Portrait | anchor'])-anchor).length>.5
head.rotation_euler.y=0.
def evaluate(key):
    return [q.value for k in D.shape_keys for q in k.key_blocks if q.name==key]
n=0
for l in [0,.5,1]:
    for r in [0,.5,1]:
        for s in [0,.4,.8,1]:
            ctl['Blink.L']=float(l);ctl['Blink.R']=float(r);ctl['Smile']=float(s)
            ctl['Brow.L']=2.*l-1;ctl['Brow.R']=2.*r-1
            update()
            for key,val in [('Close.L',l),('Close.R',r),('Smile',s)]:
                assert max(abs(k-val) for k in evaluate(key))<.00001
            for key,val in [('L',l),('R',r)]:
                check(o['Face | brow.'+key].location.z*1000,6*(val*2-1))
            check((pos(rotor)-rot).length,0);n+=1
print('EXPRESSION',n,'combinations',dict(keys))
for a in ['Blink.L','Blink.R','Smile','Brow.L','Brow.R']:ctl[a]=0.
update()
assert all(d.driver.is_valid and d.is_valid for d in drivers)
print('PASS 361 phases 97 speeds 33 poses 36 expressions 1 head turn')
if '--export'in sys.argv:
    file=Path(sys.argv[sys.argv.index('--export')+1])
    file.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
