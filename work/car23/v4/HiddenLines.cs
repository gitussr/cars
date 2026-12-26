// CPU depth-buffer plotter for the quad mesh. No display driver required.
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;
class HiddenLines {
    const int SS=3;
    const int W=1600*SS;
    static int H;
    static float[] depth;
    static byte[] ink, feature, pane;
    struct P { public float x,y,z; }
    static float Len(float x,float y) { return (float)Math.Sqrt(x*x+y*y); }
    // Only the four real perimeter edges are inked. Depth is interpolated
    // on each half independently to handle slightly non-planar quads.
    static void Fill(P a,P b,P c,byte ab,byte bc) {
        float x=b.x-a.x,y=b.y-a.y,v=c.x-a.x,w=c.y-a.y;
        float den=x*w-y*v;
        if(Math.Abs(den)<1e-6) return;
        int x0=Math.Max(0,(int)Math.Ceiling(Math.Min(a.x,Math.Min(b.x,c.x))));
        int x1=Math.Min(W-1,(int)Math.Max(a.x,Math.Max(b.x,c.x)));
        int y0=Math.Max(0,(int)Math.Ceiling(Math.Min(a.y,Math.Min(b.y,c.y))));
        int y1=Math.Min(H-1,(int)Math.Max(a.y,Math.Max(b.y,c.y)));
        float inv=1/den, wa=Len(x,y)*Math.Abs(inv)*SS,wb=Len(x-v,y-w)*Math.Abs(inv)*SS;
        wa*=ab==0?.28f:(ab==1?.55f:.84f);
        wb*=bc==0?.28f:(bc==1?.55f:.84f);
        for(int j=y0;j<=y1;j++){
            float yy=j-a.y;
            for(int i=x0;i<=x1;i++){
                float xx=i-a.x;
                float u=(xx*w-yy*v)*inv,t=(yy*x-xx*y)*inv,s=1-u-t;
                if(u<-.00001f||t<-.00001f||s<-.00001f) continue;
                int k=j*W+i;
                float z=a.z*s+b.z*u+c.z*t;
                if(z<=depth[k]) continue;
                if(ab==3){pane[k]=1;continue;}
                depth[k]=z; feature[k]=(byte)((t<wa*.55f && ab>0 || s<wb*.55f && bc>0)?255:0);
                ink[k]=(byte)Math.Max(t<wa?(ab>0?250:186):0,s<wb?(bc>0?250:186):0);
            }
        }
    }
    static void Main(string[] args){
        using (BinaryReader r=new BinaryReader(File.OpenRead(args[0]))){
            int n=r.ReadInt32(),m=r.ReadInt32();
            int[] f=new int[m*4];
            for(int i=0;i<f.Length;i++)f[i]=r.ReadInt32();
            byte[] e=r.ReadBytes(m*4);
            P[] p=new P[n];
            while(r.BaseStream.Position<r.BaseStream.Length){
                string name=r.ReadString();
                H=r.ReadInt32()*SS;
                int rw=r.ReadInt32(),rh=r.ReadInt32();
                depth=new float[H*W]; ink=new byte[H*W]; feature=new byte[H*W];
                for(int i=0;i<n;i++){
                    p[i].x=r.ReadSingle()*SS-.5f;p[i].y=r.ReadSingle()*SS-.5f;p[i].z=r.ReadSingle()+30000;
                }
                for(int i=0;i<f.Length;i+=4){
                    P a=p[f[i]],b=p[f[i+1]],c=p[f[i+2]],d=p[f[i+3]];
                    if(e[i]!=3){ Fill(a,b,c,e[i],e[i+1]); Fill(c,d,a,e[i+2],e[i+3]); }
                }
                for(int k=W+2;k<depth.Length-2*W-2;k++){
                    float z=depth[k];
                    if(Math.Abs(z-depth[k+1])>24 || Math.Abs(z-depth[k+W])>24){
                         feature[k]=feature[k+1]=255;
                        if(Math.Abs(z-depth[k+1])>24)ink[k-1]=ink[k]=ink[k+1]=ink[k+2]=255;
                        if(Math.Abs(z-depth[k+W])>24)ink[k-W]=ink[k]=ink[k+W]=ink[k+2*W]=255;
                    }
                }
                pane=new byte[H*W];
                // Wire-only windscreen, depth-tested against solid panels.
                for(int i=0;i<f.Length;i+=4) if(e[i]==3){
                    Fill(p[f[i]],p[f[i+1]],p[f[i+2]],3,3);
                    Fill(p[f[i+2]],p[f[i+3]],p[f[i]],3,3);
                    for(int j=0;j<4;j++){
                        P a=p[f[i+j]],b=p[f[i+(j+1)%4]];
                        int steps=(int)Len(a.x-b.x,a.y-b.y)+1;
                        for(int t=0;t<=steps;t++){
                            float u=(float)t/steps;
                            int x=(int)(a.x+(b.x-a.x)*u),y=(int)(a.y+(b.y-a.y)*u);
                            if(x<0||x>=W||y<0||y>=H)continue;
                            int k=y*W+x;
                            if(depth[k]<a.z+(b.z-a.z)*u+1 && ink[k]<158) ink[k]=158;
                        }
                    }
                }
                for(int i=W+1;i<pane.Length-W-1;i++){
                    if(pane[i]==0 || depth[i]>0)continue;
                    if((pane[i+1]==0 && depth[i+1]==0)||(pane[i-1]==0 && depth[i-1]==0)||
                       (pane[i+W]==0 && depth[i+W]==0)||(pane[i-W]==0 && depth[i-W]==0)){
                        ink[i]=feature[i]=255;
                    }
                }
                using(Bitmap bmp=new Bitmap(W/SS,H/SS,PixelFormat.Format24bppRgb)){
                    var b=bmp.LockBits(new Rectangle(0,0,bmp.Width,bmp.Height),ImageLockMode.WriteOnly,bmp.PixelFormat);
                    byte[] row=new byte[b.Stride];
                    for(int j=0;j<H;j+=SS) {
                        for(int i=0;i<W;i+=SS){
                            int total=0;
                            for(int y=0;y<SS;y++)for(int x=0;x<SS;x++)total+=ink[(j+y)*W+i+x];
                            byte gray=(byte)(255-total/(SS*SS));
                            int l=i/SS*3;
                            row[l]=row[l+1]=row[l+2]=gray;
                        }
                        Marshal.Copy(row,0,IntPtr.Add(b.Scan0,(j/SS)*b.Stride),b.Stride);
                    }
                    bmp.UnlockBits(b);
                    bmp.Save("views/"+name+".png",ImageFormat.Png);
                    using(var raw=File.Create(args[1]+"/"+name+".raw")){
                         byte[] line=new byte[3*W/SS];
                         for(int j=0;j<H;j+=SS){
                             for(int i=0;i<W;i+=SS){
                                 int tot=0, black=0;
                                 for(int y=0;y<SS;y++)for(int x=0;x<SS;x++){tot+=feature[(j+y)*W+i+x];black+=ink[(j+y)*W+i+x];}
                                 line[3*i/SS+2]=(byte)(black/(SS*SS)); line[3*i/SS]=(byte)(tot/(SS*SS));
                                 line[3*i/SS+1]=(byte)(depth[(j+1)*W+i+1]>0||pane[(j+1)*W+i+1]>0?1:0);
                             }
                             raw.Write(line,0,line.Length);
                         }
                         using(var src=new Bitmap("ref/"+(name=="left"||name=="right"?"side_"+name:name)+".png")){
                             var bb=src.LockBits(new Rectangle(0,0,src.Width,src.Height),ImageLockMode.ReadOnly,PixelFormat.Format24bppRgb);
                             var row2=new byte[bb.Stride];
                             var gray=new byte[src.Width];
                             for(int j=0;j<src.Height;j++){
                                 Marshal.Copy(IntPtr.Add(bb.Scan0,j*bb.Stride),row2,0,row2.Length);
                                 for(int i=0;i<src.Width;i++)gray[i]=row2[3*i];
                                 raw.Write(gray,0,gray.Length);
                             }
                             src.UnlockBits(bb);
                         }
                     }
                 }
             }
         }
    }
}
