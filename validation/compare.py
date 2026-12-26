"""Compare the sampled Blender transforms against independent geometry."""
from pathlib import Path
import json,math,hashlib
import survey
folder=Path(__file__).resolve().parent
log=json.loads((folder/'results.json').read_text(encoding='utf8'))
w=folder.parent/'Vane.blend'
with w.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==log['sha256']
assert len(log['cups_mm'])==361 and len(log['dial_deg'])==97 and len(log['grip_mm'])==33
cup=max(math.dist(q,(*survey.cup(a+120*i),0))for a,row in enumerate(log['cups_mm'])for i,q in enumerate(row))
dial=max(abs(a-(-135+11.25*i/4))for i,(w,a)in enumerate(log['dial_deg']))
pose=max(abs(v-p)for i,(d,x,y,z,l)in enumerate(log['grip_mm'])for v,p in zip([z,l],survey.arm(i-16)))
print('ERROR cup_mm %.7f dial_deg %.7f grip_mm %.7f'%(cup,dial,pose))
assert max(cup,dial,pose)<.001
assert next(d for d,x,y,z,l in log['grip_mm']if d>=0 and z>=1170)==10
print('PASS 1083 cup centers 97 needle angles 33 grip heights and displacements')
