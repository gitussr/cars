using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
// Supersampled hidden-line plotter for Blender quads. Depth discontinuities
// reinforce visible outlines without adding scene lights or materials.
class InteriorWire {
    const int S=3,W=1600*S,H=900*S;
    static float[] zbuf=new float[W*H], shade=new float[W*H];
    static byte[] wire=new byte[W*H];
    struct P { public float x,y,z; public P(BinaryReader r){x=r.ReadSingle()*S;y=r.ReadSingle()*S;z=r.ReadSingle();} }
    static void tri(P a,P b,P c,byte kind){
        float u=b.x-a.x,v=b.y-a.y,w=c.x-a.x,h=c.y-a.y;
        float det=u*h-v*w;
        if(Math.Abs(det)<.00001)return;
        int x0=Math.Max(0,(int)Math.Min(a.x,Math.Min(b.x,c.x))),x1=Math.Min(W-1,(int)Math.Max(a.x,Math.Max(b.x,c.x)));
        int y0=Math.Max(0,(int)Math.Min(a.y,Math.Min(b.y,c.y))),y1=Math.Min(H-1,(int)Math.Max(a.y,Math.Max(b.y,c.y)));
        float k=S*.235f/Math.Abs(det),m=k*(float)Math.Sqrt(u*u+v*v),n=k*(float)Math.Sqrt(w*w+h*h);
        float dz1=b.z-a.z,dz2=c.z-a.z;
        float dx=(dz1*h-dz2*v)/det,dy=(dz2*u-dz1*w)/det;
        float val=kind==2?70:kind==3?248:236-62*(1-1/(float)Math.Sqrt(1+S*S*(dx*dx+dy*dy)));
        for(int y=y0;y<=y1;y++){
            float t=y-a.y;
            for(int x=x0;x<=x1;x++){
                float r=x-a.x,i=(r*h-t*w)/det,j=(t*u-r*v)/det;
                if(i<-.00001f || j<-.00001f || i+j>1.00001f)continue;
                int p=y*W+x;
                float z=a.z+i*dz1+j*dz2;
                if(z<zbuf[p])continue;
                zbuf[p]=z;shade[p]=val;
                wire[p]=(byte)((j<m||i<n)?(kind==2?30:kind==3?56:153):0);
            }
        }
    }
    static void Main(string[] args){
        using(var r=new BinaryReader(File.OpenRead(args[0]))){
            P[] v=new P[r.ReadInt32()]; int count=r.ReadInt32();
            for(int i=0;i<v.Length;i++)v[i]=new P(r);
            for(int i=0;i<count;i++){
                P a=v[r.ReadInt32()],b=v[r.ReadInt32()],c=v[r.ReadInt32()],d=v[r.ReadInt32()];
                byte k=r.ReadByte();
                tri(a,b,d,k);tri(c,d,b,k);
            }
        }
        using(var bmp=new Bitmap(W/S,H/S,PixelFormat.Format24bppRgb)){
            var dst=bmp.LockBits(new Rectangle(0,0,W/S,H/S),ImageLockMode.WriteOnly,bmp.PixelFormat);
            byte[] data=new byte[dst.Stride*H/S];
            int[] near={-2,2,-2*W,2*W};
            int[] rays={1,-1,W,-W,W+1,W-1,-W+1,-W-1};
            System.Threading.Tasks.Parallel.For(0,H/S,y=>{
                for(int x=0;x<W/S;x++){
                    float sum=0;
                    for(int j=0;j<S;j++)for(int i=0;i<S;i++){
                        int px=x*S+i,py=y*S+j,p=py*W+px;
                        float z=zbuf[p];
                        if(z==0){sum+=249;continue;}
                        float a=shade[p]-wire[p];
                        if(px>2&&px<W-3&&py>2&&py<H-3){
                            // Ignore a continuous depth slope on receding surfaces.
                            foreach(int delta in near){
                                float step=z-zbuf[p+delta];
                                if(step>3.2f && step-Math.Max(0,zbuf[p-delta]-z)>3.2f){a=34;break;}
                            }
                        }
                        if(px>39&&px<W-40&&py>39&&py<H-40){
                            foreach(int delta in rays){
                                float diff=zbuf[p+delta*7]-z;
                                if(diff>2.7f&&diff<180)a-=6;
                                diff=zbuf[p+delta*22]-z;
                                if(diff>7&&diff<180)a-=5;
                                diff=zbuf[p+delta*39]-z;
                                if(diff>16&&diff<250)a-=3;
                            }
                        }
                        sum+=Math.Max(23,a);
                    }
                    int n=y*dst.Stride+3*x;
                    data[n]=data[n+1]=data[n+2]=(byte)(sum/(S*S));
                }
            });
            Marshal.Copy(data,0,dst.Scan0,data.Length);
            bmp.UnlockBits(dst);bmp.Save(args[1],ImageFormat.Png);
        }
    }
}
