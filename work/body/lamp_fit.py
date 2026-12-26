"""Symmetric pinhole triangulation. Pixel coordinates in the four original frames."""
import numpy as np, math,json
from pathlib import Path
D=Path(__file__).resolve().parent
cams=json.loads((D/'cameras.json').read_text())
views=['03','07','17','23']
marks={
 'Outer head':[(110,534),(358,571),(363,578),(280,532)],
 'Inner head':[(141,551),(400,584),(325,590),(345,555)],
 'Upper bend':[(144,558),(404,592),(321,597),(350,566)],
 'Lower bend':[(149,630),(411,652),(317,657),(361,650)],
 'Inner foot':[(130,663),(396,680),(330,681),(344,687)],
 'Outer foot':[(107,661),(373,681),(350,682),(309,692)],
 'Bar top':[(116.5,544),(378,579),(347,585),(316,550)],
 'Bar base':[(118,658),(384.5,675),(341.5,677),(326.5,683)],
 'Blade tip':[(114,512),(347,551),(377,554),(268,505)],
 'Ribs head':[(149,553),(410,587),(313,594),(368,560)],
 'Ribs heel':[(159,637),(430,656),(299,659),(390,657)],
 'Ribs foot':[(135,666),(416,682),(318,685),(368,695)],
 'Ledge outside':[(97,659),(350,682),(373,685),(280,695)],
 'Ledge front':[(100,675),(355,691),(368,694),(297,710)],
 'Ledge elbow':[(141,681),(432,693),(293,698),(403,711)],
 'Ledge high':[(160,639),(432,655),(296,658),(398,655)],
 'Pocket join':[(154,657),(446,672),(279,672),(414,677)]
}
def matrix(v):
 c=cams[v];f=c['f_px']
 m=np.linalg.inv(c['matrix_world'])[:3]
 if v!='17':m[:,0]*=-1
 return np.array([[f,0,-c['cx']],[0,-f,-c['cy']],[0,0,-1]])@m
M=np.stack([matrix(v) for v in views])
def project(p):
 q=M@np.r_[p,1]
 return q[:,:2]/q[:,2:]
def solve(xy):
 a=(M[:,:2]-np.asarray(xy)[:,:,None]*M[:,2:]).reshape(-1,4)
 p=np.linalg.lstsq(a[:,:3],-a[:,3],rcond=None)[0]
 for _ in range(8):
  j=np.stack([(project(p+eps)-project(p))/.00001 for eps in np.eye(3)*.00001],2)
  p-=np.linalg.lstsq(j.reshape(-1,3),(project(p)-xy).ravel(),rcond=None)[0]
 return p
def angle(x,y):
 return math.degrees(math.atan2(y[0]-x[0],y[1]-x[1]))
if __name__=='__main__':
 pts={name:solve(xy) for name,xy in marks.items()}
 lines=['# Turbobreak exterior | Review 5, lamp corners','',
 '## Measurement checkpoint before modelling','',
 'I marked the near lamp in each original image, using the image-left lamp for 03. Pixel origin is the top left. The housing follows the main bezel outside the clear cover. The rib frame is a separate outline. The ledge elbow is where the forward lip turns towards the pocket. Dark junctions and flare make these picks approximate. [Method and picks](lamp_fit.py) / [Solved points in metres](lamp_points.json).','',
 'I mirrored X for 03, 07 and 23, then minimized summed squared image distances with the four fixed pinhole cameras. All four observations have equal weight. Each image cell gives the measured x,y and the Euclidean reprojection error in pixels after the slash. XYZ is for the positive X side.','',
 '|Landmark|03|07|17|23|X, Y, Z in m|RMS px|','|---|---|---|---|---|---|---:|']
 for name,p in pts.items():
  xy=marks[name];err=np.linalg.norm(project(p)-xy,axis=1)
  lines.append('|'+name+'|'+''.join(f'{x},{y} / {e:.2f}|' for (x,y),e in zip(xy,err))+', '.join(f'{a:.4f}' for a in p)+f'|{np.mean(err**2)**.5:.2f}|')
  print(name,p.round(4),project(p).round(1).tolist())
 lines+=['','Signed tilt from vertical, top to bottom, positive to image right.','', '|View|Photo|Free fit|','|---|---:|---:|']
 for i,v in enumerate(views):
  a,b=[marks[n][i] for n in ('Bar top','Bar base')]
  c,d=[project(pts[n])[i] for n in ('Bar top','Bar base')]
  lines.append(f'|{v}|{angle(a,b):+.2f}°|{angle(c,d):+.2f}°|')
 print(*lines[-4:],sep='\n')
 (D/'lamp_points.json').write_text(json.dumps({k:v.tolist() for k,v in pts.items()},indent=2))
 old=(D/'v5/report.md').read_text(encoding='utf-8-sig')
 target=D/'report.md'
 if 'Measurement checkpoint before modelling' not in target.read_text(encoding='utf-8-sig'):
  target.write_text('\n'.join(lines)+'\n\n## Build checkpoints\n\n1. Round 26 records the original v5 corner using the same magnified frusta as the upcoming clay and colour tests. No model changes at measurement time.\n\n---\n\n'+old,encoding='utf-8')
