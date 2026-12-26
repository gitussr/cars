"""Fair construction rails. Native pixel coordinates are used only for picking segments."""
import json, numpy as np
from pathlib import Path
from functools import lru_cache
@lru_cache(None)
def source(view):
    return json.loads(Path('trace/'+view+'.json').read_text())
side=source('side_left')
plan=source('top')
K=side['mm_per_px']
P=plan['mm_per_px']
x0,_,_,ground=side['bounds_px']
tip,yt,_,yb=plan['bounds_px']
def ellipse(name):
    d=side['ellipse_guides'][name]['fitted']
    return d['center'][0],np.mean(d['semiaxes'])*K
origin=np.mean([ellipse(n+'.rim')[0] for n in ('front','rear')])
def U(x):return (x-origin)*K
def Z(y):return (ground-y)*K
def X(u):return u/K+origin
def Y(z):return ground-z/K
def raw(view,key):
    return np.asarray(source(view)['curves'][key]['points'],float)
def pick(a,p):return int(np.argmin(((a-p)**2).sum(1)))
def section(a,start=None,end=None):
    i=pick(a,start) if start else 0
    j=pick(a,end) if end else len(a)-1
    return a[i:j+1] if j>=i else a[j:i+1][::-1]
def fair(a,tol=1.35):
    # Chord-error breakpoints and arc-length Hermite interpolation.
    if len(a)<4:return a
    def split(i,j):
        if j<=i+1:return [i]
        v=a[j]-a[i];d=a[i+1:j]-a[i]
        e=np.linalg.norm(d-np.clip(d@v/max(1e-8,v@v),0,1)[:,None]*v,axis=1)
        k=e.argmax()
        if e[k]<tol:return [i]
        k+=i+1
        return split(i,k)+split(k,j)
    b=a[split(0,len(a)-1)+[len(a)-1]]
    v=np.diff(b,axis=0);dist=np.linalg.norm(v,axis=1)
    v/=np.maximum(dist[:,None],1e-6)
    m=np.vstack((v[0],(v[1:]+v[:-1])/2,v[-1]))
    corners=(v[1:]*v[:-1]).sum(1)<.65
    m[1:-1][corners]=0
    # Bound displacement on long nearly straight segments beside a corner.
    def tangent(j,i):
        diff=m[j]-v[i]
        return v[i]+diff*min(1,6*tol/max(1e-6,dist[i]*np.linalg.norm(diff)))
    q=[]
    for i,d in enumerate(dist):
        t=np.arange(max(3,int(d)) )[:,None]/max(3,int(d))
        q.append(b[i]+(b[i+1]-b[i])*t*t*(3-2*t)+d*t*(1-t)*((1-t)*tangent(i,i)-t*tangent(i+1,i)))
    return np.vstack(q+[b[-1:]])
@lru_cache(None)
def path(key,start=None,end=None,view='side_left',tol=1.35):
    return fair(section(raw(view,key),start,end),tol)
def resample(a,n):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    return np.stack([np.interp(np.linspace(0,d[-1],n+1),d,c) for c in a.T],axis=1)
def graph(a,ind=0):
    b=a[a[:,ind].argsort()]
    x=b[:,ind].copy();y=b[:,1-ind].copy()
    return lambda t:np.interp(t,x,y)
def profile(key,start=None,end=None,inv=False):
    a=path(key,start,end)
    return graph(np.stack((U(a[:,0]),Z(a[:,1])),1),int(inv))
def top(name):return path(name,view='top')
def span(name):return np.ptp(top(name)[:,1])*P/2
def pair(a,b):
    f,g=graph(top(a)),graph(top(b))
    return lambda t:(g(t)-f(t))*P/2
def section_shape(view,name,axis=768):
    a=path(name,view=view)
    f=graph(a)
    w=min(axis-a[:,0].min(),a[:,0].max()-axis)
    y0=f(axis)
    def delta(t):return (f(axis-w*t)+f(axis+w*t))/2-y0
    return lambda t:delta(t)/max(.01,delta(1))
def plan_nose(name):
    a=top(name);y=(a[:,1].min()+a[:,1].max())/2
    f=graph(a,1)
    return lambda x:P*((f(y-x/P)+f(y+x/P))*.5-f(y))
def station(name,ind=0):return U(path(name)[ind,0])



def spline(a,knots=(),axis=0):
    # C2 regression spline in a truncated cubic basis. Solve once in
    # scaled coordinates, preserving the original (unfiltered) check data.
    x,y=a[:,axis],a[:,1-axis]
    lo=x.min(); d=np.ptp(x)
    k=(np.asarray(knots)-lo)/d
    def basis(v):
        return np.stack([v**i for i in range(4)]+[np.maximum(v-b,0)**3 for b in k],-1)
    coeff=np.linalg.lstsq(basis((x-lo)/d),y,rcond=None)[0]
    return lambda t:basis(np.clip((t-lo)/d,0,1))@coeff

def fitted(key,knots=(),start=None,end=None,view='side_left'):
    return spline(section(raw(view,key),start,end),knots)

def softloop(key,sigma=4):
    a=raw('side_left',key)
    p=resample(a,round(np.linalg.norm(np.diff(a,axis=0),axis=1).sum()))[:-1]
    u=np.arange(-3*sigma,3*sigma+1)
    w=np.exp(-.5*(u/sigma)**2)
    q=sum(v*np.roll(p,i,axis=0) for i,v in zip(u,w/w.sum()))
    return np.vstack([q,q[:1]])
