// Recompose the mod's animated sheets in a small diorama. Each scene loops in 4.8 seconds.
using System;
using System.IO;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Threading;
public sealed class SpriteLoop : IDisposable {
  [DllImport("kernel32.dll")] static extern bool GlobalMemoryStatusEx([In,Out] ulong[] data);
  static void Guard(){
    ulong[] m=new ulong[8]; m[0]=64;
    while (true) {
      if (!GlobalMemoryStatusEx(m)) throw new Exception("memory query failed");
      if (m[2]>=(ulong)(3.85*1073741824)) return;
      Thread.Sleep(3000);
    }
  }
  class Art {
    public string file;
    public int w,h,dx,dy,scale,cols,count;
    public Art(string[] a) {
      file=a[1]; w=int.Parse(a[2]);h=int.Parse(a[3]);dx=R(64*double.Parse(a[4]));dy=R(64*double.Parse(a[5]));scale=int.Parse(a[6]);cols=int.Parse(a[7]);count=int.Parse(a[8]);
    }
  }
  readonly Dictionary<string,Art> art=new Dictionary<string,Art>();
  readonly Dictionary<string,Bitmap> imgs=new Dictionary<string,Bitmap>();
  const int W=896, H=448;
  string root,src,scene;
  Bitmap target;
  Graphics g;
  double t;
  static int R(double x){return (int)Math.Round(x);}
  static double Phase(double x) {return x-Math.Floor(x);}
  const double PI = Math.PI;
  const int N=60;
  SpriteLoop(string folder,string pick) {
    root=folder;src=Path.GetFullPath(Path.Combine(root,"../../mod/kettlevale/graphics"));scene=pick;
    foreach(string row in File.ReadAllLines(Path.Combine(root,"manifest.txt"))){
      var a=row.Split('|');art[a[0]]=new Art(a);
    }
    Directory.CreateDirectory(Path.Combine(folder,pick));
  }
  Bitmap Img(string name){
    Bitmap b;
    if(!imgs.TryGetValue(name,out b)) {
      Guard();
      using(var srcImg=new Bitmap(Path.Combine(src,name+".png"))){
        b=srcImg.Clone(new Rectangle(0,0,srcImg.Width,srcImg.Height),PixelFormat.Format32bppPArgb);
        imgs[name]=b;
      }
    }
    return b;
  }
  ImageAttributes Mod(float r,float green,float b,float alpha) {
    ColorMatrix m=new ColorMatrix();
    m.Matrix00=r;m.Matrix11=green;m.Matrix22=b;m.Matrix33=alpha;
    ImageAttributes att=new ImageAttributes();att.SetColorMatrix(m);att.SetWrapMode(WrapMode.TileFlipXY);
    return att;
  }
  void Put(string name,int x,int y,int index=0,ImageAttributes tone=null) {
    Art a=art[name];Bitmap b=Img(a.file);
    Rectangle dest=new Rectangle(x+a.dx-(a.w*a.scale)/2,y+a.dy-(a.h*a.scale)/2,a.w*a.scale,a.h*a.scale);
    int sx=index%a.cols*a.w,sy=index/a.cols*a.h;
    if (sy+a.h>b.Height) throw new Exception("out of range "+name);
    g.DrawImage(b,dest,sx,sy,a.w,a.h,GraphicsUnit.Pixel,tone);
  }
  void Shadow(string name,int x,int y,int i=0){
    if(art.ContainsKey(name+".shade"))Put(name+".shade",x,y,i);
  }
  void Prop(string name,int x,int y,int index=0) {
    Shadow(name,x,y,index);Put(name,x,y,index);
  }
  void Machine(string name,int x,int y,double cycles=1,double offset=0) {
    int count=art.ContainsKey(name+".anim0")?art[name+".anim0"].count:1;
    // A half-frame must round the same way after a full turn.
    // Frame 60 is sampled independently to check the actual seam.
    int f=(int)Math.Floor(count*Phase(t*cycles+offset)+.5+1e-9)%count;
    if(art.ContainsKey(name))Put(name,x,y);
    for(int i=0;art.ContainsKey(name+".anim"+i);i++)Put(name+".anim"+i,x,y,f);
    if (art.ContainsKey(name+".tint0")) {
      using(var tone=name=="brick-oven"?Mod(.80f,.50f,.22f,1):name=="fruit-press"?Mod(.92f,.34f,.16f,1):Mod(.98f,.86f,.50f,1))
        Put(name+".tint0",x,y,f,tone);
    }
  }
  void Ground(string file, int x,int y) {
    g.DrawImage(Img("terrain/"+file),new Rectangle(0,0,W,H),x,y,W,H,GraphicsUnit.Pixel);
  }
  void Icon(string n,double x,double y,int size=30) {
    Bitmap b=Img("icons/"+n);
    var d=new Rectangle(R(x)-size/2,R(y)-size/2,size,size);
    using(var shade=Mod(0,0,0,.45f)){
      var sd=d;sd.Offset(3,4);g.DrawImage(b,sd,0,0,b.Width,b.Height,GraphicsUnit.Pixel,shade);
    }
    g.DrawImage(b,d,0,0,b.Width,b.Height,GraphicsUnit.Pixel);
  }
  void Link(string n,double x,double y,double tx,double ty,bool shadow) {
    Bitmap b=Img("set/arm-tongs-"+n);
    double dx=tx-x,dy=ty-y;
    double len=Math.Sqrt(dx*dx+dy*dy);
    var saved=g.Save();
    g.TranslateTransform((float)x,(float)y);
    g.RotateTransform((float)(Math.Atan2(dx,-dy)*180/PI));
    double unit=len/(b.Height-36);
    Rectangle dest=new Rectangle(-23,-R(unit*(b.Height-18)),46,R(unit*b.Height));
    if(shadow) {
      using(var sh=Mod(0,0,0,.44f))g.DrawImage(b,dest,0,0,b.Width,b.Height,GraphicsUnit.Pixel,sh);
    }
    else g.DrawImage(b,dest,0,0,b.Width,b.Height,GraphicsUnit.Pixel);
    g.Restore(saved);
  }
  void Arm(int x,int y,int dir,double p,string item,int startDist,int endDist) {
    // dir=0 left to right, 1 from the wheat lane, 2 to the loaf lane.
    // The elbow stays aloft while the wrist swings in a half circle.
    p=Phase(p);
    double travel= p<.5? 2*p:2-2*p;
    double a=PI*travel;
    double reach=startDist+(endDist-startDist)*(.5-.5*Math.Cos(a));
    double lift=Math.Sin(a);
    double dx=dir==0?-Math.Cos(a)*reach:(dir==1?-1:1)*Math.Sin(a)*reach;
    double dy=dir==0?Math.Sin(a)*reach*.76:(dir==1?1:-1)*Math.Cos(a)*reach;
    double kx=x+dx*.48,ky=y+dy*.48;
    double hx=x+dx,hy=y+dy;
    double z=10+lift*18;
    if(dir==1)z-=4*(1-travel);
    if(dir==2)z-=4*travel;
    bool full=p<.5;
    string finger=full?"closed":"open";
    Link("upper",x+10,y,kx+56,ky,true);
    Link(finger,kx+56,ky,hx+z,hy,true);
    Put("arm-base",x,y);
    Link("upper",x,y-12,kx,ky-52,false);
    Link(finger,kx,ky-52,hx,hy-z,false);
    if(full)Icon(item,hx,hy-z,32);
  }
  void Belt(int y,int from,int to,string cargo="wheat",string output="country-loaf") {
    int f=R(t*288)%16;
    for(int x=0;x<=W;x+=64)Put("belt",x,y,16+f);
    // Every item is taken at the pickup point or released at its drop point.
    double wheat=Phase(t*4),bread=Phase(t*4-.5-.25);
    for(int i=1;i<8;i++) {
      double x=from+(i-wheat)*144;
      if(x<W+24)Icon(cargo,x,y-18,31);
    }
    for(int i=0;i<8;i++) {
      double x=to-(i+bread)*144;
      if(x>-24)Icon(output,x,y+6,32);
    }
  }
  void Bakery(){
    Ground("meadow",137,521);
    for(int j=0;j<5;j++)for(int i=0;i<2;i++)Put("ore-wheat",i*58-19,j*70+49,24+((i*3+j*5)%8));
    Prop("tree",878,220,7);
    Prop("flower-bed",316,36,3); Prop("flower-bed",580,36,1);
    Prop("pebbles",216,38,0); Prop("poppies",833,276,1); Prop("tuft",212,67,1);
    Prop("daisies",272,334,0); Prop("cornflowers",44,339,1);
    Prop("mushrooms",844,340,1); Prop("tuft",539,336,0);Prop("poppies",606,332,2);
    Prop("pipe",448,4,2);Prop("pipe",448,68,2);Prop("socket",448,68,0);
    Shadow("millstone",192,196); Shadow("kneader",448,196); Shadow("brick-oven",704,196);
    Shadow("arm-base",320,196);Shadow("arm-base",576,196);Shadow("arm-base",192,324);Shadow("arm-base",704,324);
    Belt(388,192,704);
    Machine("millstone",192,196,1,.08);
    Machine("kneader",448,196,2,.32);
    Machine("brick-oven",704,196,2);
    Arm(320,196,0,t*4+.23,"flour",65,65);
    Arm(576,196,0,t*4+.58,"dough",65,65);
    Arm(192,324,1,t*4,"wheat",52,65);
    Arm(704,324,2,t*4-.25,"country-loaf",65,76);
  }
  void Cider(){
    Ground("clover",840,424);
    g.TranslateTransform(0,-8);
    Prop("tree",12,135,8);
    Prop("tree",826,83,4);
    Prop("daisies",234,70,0); Prop("poppies",803,34,0);
    Prop("cornflowers",441,340,2); Prop("tuft",226,374,3);
    Prop("poppies",295,376,2);Prop("tuft",266,122,0);
    Prop("pebbles",605,80,2);Prop("pebbles",33,372,3);
    Prop("flower-bed",541,64,0);Prop("flower-bed",497,362,1);
    Shadow("fruit-press",128,236);Shadow("fermenting-tub",384,172);Shadow("barrel-cellar",704,236);
    Prop("socket",256,236,1);Prop("socket",256,236,3); Prop("pipe",256,236,3);
    Prop("socket",512,172,1);Prop("socket",512,172,3); Prop("pipe",512,172,3);
    Prop("socket",512,300,3);Prop("socket",512,300,11);Prop("socket",256,108,3);Prop("socket",256,108,7);
    Belt(428,128,W+200,"apple","clay-jug");
    Machine("fruit-press",128,236,1,.17);Machine("fermenting-tub",384,172,1,.25);
    Machine("barrel-cellar",704,236,1,.12);
    Prop("produce-crate",384,364);
    Shadow("arm-base",384,300);
    Arm(384,300,1,t*2+.23,"levain",64,65);
    Shadow("arm-base",128,364);
    Arm(128,364,1,t*4,"apple",52,65);
  }
  void Cake(){
    Ground("meadow",855,734);
    g.TranslateTransform(-26,-20);
    Prop("tree",941,98,2);
    Prop("poppies",273,76,0);Prop("daisies",575,64,1);
    Prop("tuft",321,337,2); Prop("cornflowers",82,430,2);
    Prop("poppies",349,446,2); Prop("tuft",810,59,1);
    Prop("tuft",798,450,0); Prop("poppies",749,445,0);Prop("tuft",36,197,1);
    Prop("mushrooms",250,446,1);Prop("daisies",644,437,0);
    Shadow("conche",128,233);Shadow("stand-mixer",416,265);Shadow("decorating-table",736,265);
    Prop("pipe",128,-23,2);Prop("pipe",128,41,2);Prop("pipe",128,105,2);Prop("socket",128,105,0);
    Prop("pipe",384,-23,2);Prop("pipe",384,41,2);Prop("pipe",384,105,2);Prop("socket-inset",384,105,0);
    Prop("socket",128,361,2);Prop("socket-inset",384,425,2);
    Prop("pipe",640,105,7);
    for(int y=105;y<420;y+=64)Prop("pipe",576,y,y==105?6:2);
    Prop("socket-inset",640,105,4);
    Prop("pipe",128,361,4);Prop("pipe",192,361,3);Prop("cellar-pipe",256,361,3);
    Prop("cellar-pipe",640,361,1);Prop("pipe",704,361,3);Prop("pipe",768,361,3);Prop("pipe",832,361,3);
    Prop("pipe",384,425,4);
    for(int x=448;x<576;x+=64)Prop("pipe",x,425,3);
    Prop("pipe",576,425,5);
    Prop("pipe",832,105,6);Prop("socket-inset",832,105,8);
    for(int y=105;y<=361;y+=64)Prop("pipe",896,y,y==105?7:y==361?5:2);
    Machine("conche",128,233,1,.06);Machine("stand-mixer",416,265,3,.06);
    Machine("decorating-table",736,265,1,.12);
  }
  void Frame(int frame) {
    Guard();
    t=(double)frame/N;
    using(target=new Bitmap(W,H,PixelFormat.Format24bppRgb))
    using(g=Graphics.FromImage(target)) {
      g.CompositingQuality=CompositingQuality.HighSpeed;
      g.InterpolationMode=InterpolationMode.HighQualityBicubic;
      g.PixelOffsetMode=PixelOffsetMode.Half;
      if (scene=="bakery") Bakery();
      else if (scene=="cider") Cider();
      else if (scene=="cake") Cake();
      else throw new ArgumentException(scene);
      target.Save(Path.Combine(root,scene,frame.ToString("000")+".png"),ImageFormat.Png);
    }
  }
  public void Dispose() {foreach(Bitmap b in imgs.Values)b.Dispose();}
  public static void Run(string root,string scene,int count) {
    Thread.CurrentThread.CurrentCulture=CultureInfo.InvariantCulture;
    using(var tool=new SpriteLoop(root,scene)){
      for(int frame=0;frame<count;frame++) tool.Frame(frame);
    }
  }
}
