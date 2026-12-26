"""Photo 18 metrology and a separate detail-only camera for 20. Units m/px."""
from pathlib import Path
import numpy as np,json
D=Path(__file__).resolve().parent
cams=json.loads((D/'cameras.json').read_text())
def project(c,p):
 m=np.array(c['matrix_world']);x,y,z=((np.asarray(p)-m[:3,3])@m[:3,:3]).T
 return np.stack((c['cx']-c['f_px']*x/z,c['cy']+c['f_px']*y/z),-1)
def wheel(c,d,r,a):
 a=np.deg2rad(a);r=np.asarray(r)
 return project(c,np.stack([a*0+.865+d,1.5355+r*np.cos(a),.4188+r*np.sin(a)],-1))
def inv18(uv,d=.13):
 c=cams['18'];m=np.array(c['matrix_world'])
 u,v=uv.T
 rays=np.stack([(u-c['cx'])/c['f_px'],(c['cy']-v)/c['f_px'],-np.ones_like(v)],1)@m[:3,:3].T
 yz=m[1:3,3]+rays[:,1:]*((.865+d-m[0,3])/rays[:,0])[:,None]-[1.5355,.4188]
 return np.linalg.norm(yz,axis=1),np.rad2deg(np.arctan2(yz[:,1],yz[:,0]))%360
# Picks in a 5x enlargement of (270,630) to (470,830).
def pick(p):return np.array(p)/5+[270,630]
hub=pick([495,482]);lugs=pick([[590,467],[530,395],[436,410],[401,493],[461,567],[557,557]])
shift=hub-wheel(cams['18'],.082,0,0)
r,t=inv18(lugs-shift,.076)
phase=np.mean(t-np.arange(6)*60)
print('lug',r,t,'phase',phase,'hub residual',shift)
def tab(pts,model):
 for pt,pre in zip(pts,model):print(*(np.round(i,2) for i in (pt,pre,np.linalg.norm(pt-pre))))
tab(lugs,wheel(cams['18'],.076,.069,phase+np.arange(6)*60))
# Read the edges on opposite sides of the top opening.
edges=pick([[508,345],[468,345],[450,353],[413,372],[564,77],[472,74],[376,82],[292,118],[517,145],[352,175]])
r,t=inv18(edges-shift)
print(np.round(np.c_[edges,1000*r,t],2))
for i in (0,2,4,6):
 print('width',np.linalg.norm(np.diff(edges[i:i+2],axis=0))/278*1000,'mid angle',np.mean(t[i:i+2]))
tab(edges,wheel(cams['18'],np.array([.099]*4+[.13]*6),[.103]*4+[.305]*4+[.252]*2,np.array([-16,0,0,16,-18,-6,6,18,-12,12])+98.5))
# 20. Aim at the cap. Constrain perspective with the unoccluded lip
# and tyre contour. Use the arch, blade and lamp only as weak depth cues.
scan=next(o for o in json.loads((D.parent/'scan/references.json').read_text(encoding='utf-8-sig'))['landmarks'] if o['id']==20)
base=np.array([-0.9505,-1.5355,.4188])
def cam(p):
 a,b,r,d,f,u,v=p
 right=np.array([np.cos(a),np.sin(a),0]);back=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
 up=np.cross(back,right)
 m=np.eye(4);m[:3,:3]=np.stack([right*np.cos(r)+up*np.sin(r),up*np.cos(r)-right*np.sin(r),back],1)
 m[:3,3]=base+d*back
 return dict(file=scan['file'],resolution=[736,981],matrix_world=m.tolist(),f_px=f*d,cx=u,cy=v)
lip=np.array([[370,382],[324,390],[273,419],[239,458],[213,528],[219,599],[251,677],[305,729],[371,752],[425,742],[474,711]])
tire=np.array([[369,336],[274,370],[214,453],[197,542],[204,602],[239,692],[286,743],[361,782],[410,790]])
def circle_err(c,pts,R,d):
 m=np.array(c['matrix_world'])
 u,v=pts.T
 ray=np.stack([(u-c['cx'])/c['f_px'],(c['cy']-v)/c['f_px'],-np.ones_like(v)],1)@m[:3,:3].T
 q=m[:3,3]+ray*((-.8685-d-m[0,3])/ray[:,0])[:,None]-base
 return 540*(np.linalg.norm(q[:,1:],axis=1)-R)
def err(p):
 c=cam(p)
 return np.r_[project(c,base)-[371,567],circle_err(c,lip,.32,.136)*.65,
  circle_err(c,tire,.416,.111)*.25,
  (project(c,[-1.023,-1.5355,.928])-[340,296])*.18,
  (project(c,[-.945,-2.22,.637])-[610,478])*.083,
  (project(c,[-.98,-2.11,1.08])-[501,146])*.083,
  (p[:4]-[-1.,.12,0,3])*[6,14,105,3]]
p=np.array([-1.,.12,0,3.,560,371,567])
for i in range(50):
 a=err(p);J=np.stack([(err(p+h)-a)/1e-5 for h in np.eye(7)*1e-5],1)
 p-=np.linalg.lstsq(J,a,rcond=None)[0]*.6
print(p,err(p))
(D/'wheel20.json').write_text(json.dumps(cam(p),indent=2))
for v,obs in [('23',[200,698]),('07',[304,697]),('17',[432,695]),('13',[283,680]),('20',[371,567])]:
 c=cam(p) if v=='20' else cams[v]
 s=1 if v in ['17','13'] else -1
 tab([obs],[project(c,[s*.9505,-1.5355,.4188])])
