from pathlib import Path
import numpy as np, json, re
D=Path(__file__).resolve().parent
data=json.loads((D.parent/'scan/references.json').read_text(encoding='utf-8-sig'))
obs=[o for o in data['landmarks'] if o['id']!=20]
# body-left x, longitudinal y, elevation z and independent prior standard deviations in metres
p={}
def add(name,x,y,z,s=(.045,.09,.05)):
 p[name]=([x,y,z],s)
for a,sg,t in [('front',-1,.8685),('rear',1,.865)]:
 y=1.5355*sg
 add(a+'_wheel_centre',t+.107,y,.4188,(.01,0,0))
 add(a+'_tyre_contact',t,y,0,(0,0,0))
 add(a+'_arch_crown',1.023,y,.934,(.008,.02,.04))
add('rear_arch_front_base',1,1.04,.42)
add('rear_arch_rear_base',1,2.03,.42)
add('roof_shoulder',.71,-.36,1.865)
add('roof_crown',0,.35,1.909,(0,.5,.012))
for n,y in zip(['front','mid','rear'],[-.36,.87,2.15]):add('roof_'+n,.793,y,1.864,(.018,.18,.018))
add('windscreen_top',.755,-.43,1.813)
add('windscreen_base',.9,-1.085,1.36)
add('mirror_tip',1.227,-.864,1.4)
add('grille_top',.67,-2.488,1.105)
add('grille_bottom',.55,-2.5,.7)
add('grille_bottom_mid',0,-2.56,.67,(0,.03,.05))
add('front_blade_outer',.997,-2.12,1.12)
add('front_blade_inner',.69,-2.48,1.10)
for n,x,y,z in [('top_outer',.98,-2.275,1.036),('top_inner',.841,-2.39,.98),('bottom_outer',.97,-2.35,.6),('bottom_inner',.87,-2.4,.59)]:add('front_lamp_'+n,x,y,z)
add('front_bumper_shoulder',1.03,-2.24,.58,(0,.12,.05))
add('front_bumper_lip',.988,-2.19,.256)
add('front_bumper_lip_step',.578,-2.5,.235)
for n,y,z in [('front_door_leading_at_belt',-.97,1.195),('front_door_leading_at_sill',-.94,.413),('doors_join_at_roof',.175,1.833),('doors_join_at_belt',.19,1.29),('doors_join_mid',.19,.847),('doors_join_at_sill',.19,.413),('rear_door_trailing_at_roof',1.07,1.84),('rear_door_trailing_at_belt',1.29,1.35),('rear_door_trailing_at_crease',1.3,1.212),('rear_door_trailing_near_arch',1.18,.92),('rear_door_trailing_at_sill',1,.422)]:
 add(n,.82 if z>1.7 else .961 if z>1.25 else .996,y,z,(.019,.13,.05))
add('spoiler_tip',.806,2.486,1.824)
for n,y,z in [('front_top',1.276,1.78),('rear_top',2.255,1.78),('front_base',1.61,1.354),('rear_base',2.47,1.354)]:add('quarter_glass_'+n,.84 if z>1.5 else .935,y,z)
add('fuel_flap_top_front',1,2.07,1.102)
add('fuel_flap_bottom_rear',1,2.30,.93)
add('rear_glass_top',.79,2.38,1.756)
add('rear_glass_base',.854,2.675,1.344)
for n,x,y,z in [('top_inner',.8,2.38,1.77),('top_outer',.838,2.36,1.77),('knee',.89,2.682,1.344),('bottom_inner',.88,2.697,.804),('bottom_outer',.994,2.529,.84)]:
 add('rear_lamp_'+n,x,y,z)
add('rear_bumper_corner',.96,2.722,.788)
add('rear_bumper_shoulder',1.007,2.68,.69,(.025,.15,.06))
add('rear_bumper_lip',.937,2.725,.303)
for n,x in [('inboard',.568),('outboard',.752)]:add('exhaust_'+n+'_opening_centre',x,2.771,.294)
# fixed extreme stations and extra silhouette guides from studio set
add('front_extent',0,-2.595,.305,(0,0,.022))
add('rear_extent',0,2.815,.655,(0,0,.046))
add('rail_peak',.635,.2,1.938,(.04,.35,0))
extra={3:{'front_extent':(368,755),'rail_peak':(479,326)},7:{'front_extent':(573,738)},13:{'front_extent':(48,688)},15:{'rear_extent':(134,687)},17:{'front_extent':(148,735)},19:{'rear_extent':(91,663)},23:{'front_extent':(577,744)}}
keys=list(p)
idx=[]; target=[]; names=[]
for i,o in enumerate(obs):
 for n,a in o['points'].items():
  k=re.sub('(left|right)_','',n)
  names.append(n)
  idx.append([i,keys.index(k),-1 if 'right' in n else 1]);target.append([a['x'],a['y'],a['confidence']])
nscan=len(names)
for i,o in enumerate(obs):
 for n,uv in extra.get(o['id'],{}).items():
  idx.append([i,keys.index(n),1]);target.append([*uv,.55])
ci,pi,side=np.array(idx).T
target=np.array(target)
# azimuth, elevation, roll, distance, scale at aim point, pixel translation, aim y
C=np.array([[0,6,0,9,201,368,528,0],[-40,7,0,8,155,350,530,0],[65,6,0,8,139,386,546,0],[-136,7,0,6,243,415,519,1.8],[40,7,0,8,155,392,530,0],[90,5,0,6,229,369,575,1.5355],[-125,7,0,8,145,388,534,0],[-45,10,0,6,235,329,499,-1.6]],float)
P,S=np.array(list(p.values())).transpose(1,0,2)
M=np.c_[C[:,:3]*np.pi/180,np.log(C[:,3:5]),C[:,5:7]]
T=np.tile([.18,.095,.018,.31,.25,100,90],(len(C),1))
bounds=np.array([1.03 if k!='mirror_tip' else 1.32 for k in keys])
mask=S>0
def unpack(x):
 c=M+x[:M.size].reshape(M.shape)*T
 l=P.copy();l[mask]+=x[M.size:]*S[mask]
 l[:,0]=np.minimum(l[:,0],bounds)
 l[:,1]=np.clip(l[:,1],-2.595,2.815)
 return c,l
def project(x,getmat=False):
 c,l=unpack(x)
 a,b,r,d,f,u,v=c.T
 d=np.exp(d);f=np.exp(f)*d
 right=np.stack([np.cos(a),np.sin(a),a*0],1)
 back=np.stack([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)],1)
 up=np.cross(back,right)
 h=np.cos(r)[:,None];s=np.sin(r)[:,None]
 R=np.stack([right*h+up*s,up*h-right*s,back],1)
 loc=back*d[:,None]+np.stack([a*0,C[:,7],1+a*0],1)
 # exact recenter via rotation-equivalent image shift? use u,v as principal point with prior
 if getmat:return R,loc,f,u,v
 w=l[pi].copy();w[:,0]*=side
 X,Y,Z=np.einsum('nij,nj->ni',R[ci],w-loc[ci]).T
 return np.stack([u[ci]-f[ci]*X/Z,v[ci]+f[ci]*Y/Z],1)
def residual(x):return project(x)-target[:,:2]
x=np.zeros(M.size+mask.sum())
# weak lens shift and rotation priors
reg=np.ones_like(x); reg[:M.size]=np.tile([.55,1,1.6,1,1,4,3],len(C))
def loss(x,scale):
 return sum(target[:,2]**2*np.array([2.5 if ('wheel' in n or 'contact' in n) else 1 for n in names]+[1]*(len(target)-nscan))*2*scale**2*(np.sqrt(1+(residual(x)**2).sum(1)/scale**2)-1))+9*sum((reg*x)**2)
for step in range(36):
 scale=max(4,21*.78**step)
 err=residual(x)
 w=np.repeat(target[:,2]**2*np.array([2.5 if ('wheel' in n or 'contact' in n) else 1 for n in names]+[1]*(len(target)-nscan))/np.sqrt(1+(err**2).sum(1)/scale**2),2)
 J=np.array([((residual(x+t)-err)/.00001).flatten() for t in np.eye(len(x))*.00001])
 grad=(J*w)@err.flatten()+9*x*reg**2
 dx=np.linalg.solve((J*w)@J.T+np.diag(9*reg**2),grad)
 while loss(x-dx,scale)>loss(x,scale) and np.linalg.norm(dx)>1e-6:dx*=.5
 x-=dx
 if np.linalg.norm(dx)<1e-5 and scale==4:break
R,loc,f,u,v=project(x,True)
c,l=unpack(x)
# fixed design envelope. Bound constrained least squares for side skin and ends
cams={};lm={};errors={}
for i,o in enumerate(obs):
 id='%02d'%o['id']
 mat=np.eye(4);mat[:3,:3]=R[i].T;mat[:3,3]=loc[i]
 cams[id]=dict(file=o['file'],resolution=[736,981],f_px=f[i],cx=u[i],cy=v[i],matrix_world=mat.tolist())
 e={};pr=project(x)
 for j in np.where(ci[:nscan]==i)[0]:
  lm[names[j]]=(l[pi[j]]*[side[j],1,1]).tolist()
  e[names[j]]=dict(projected=pr[j].tolist(),confidence=target[j,2],observed=target[j,:2].tolist(),px=np.linalg.norm(pr[j]-target[j,:2]))
 d=np.array([a['px'] for a in e.values()])
 errors[id]=dict(median=np.median(d),rms=np.sqrt(np.mean(d**2)),maximum=max(d),points=e)
 print(id,'med/rms',np.round([np.median(d),np.sqrt(np.mean(d**2))],2),'cam',np.round([*loc[i],f[i],u[i],v[i]],2),'worst',[(k,round(e[k]['px'],1)) for k in sorted(e,key=lambda k:-e[k]['px'])[:4]])
for k,a in zip(keys,l): print(k,a.round(4))
def save(name,a):(D/(name+'.json')).write_text(json.dumps(a,indent=2))
save('cameras',cams);save('reprojection',errors)
for k in ['front_extent','rear_extent','rail_peak']:lm[k]=l[keys.index(k)].tolist()
save('landmarks3d',dict(units='metres',axes='X car left, Y aft, Z up',points=lm,dimensions=dict(width=2.06,height=1.938,length=5.41,front_track=1.737,rear_track=1.73,wheelbase=3.071,tyre_radius=.4188,tyre_width=.285)))


