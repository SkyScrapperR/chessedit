"""Semua shader mesin chess-edit (GLSL 330, jalan di GPU laptop biasa maupun CPU)."""

BISING = """
float h1(float n){return fract(sin(n)*43758.5453);}
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float bising(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*bising(p);p=p*2.03+7.1;a*=.5;}return s;}
vec2 acak2(vec2 p,float s){float a=fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))+s*.61803));
 float b=fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453+s*.7548777);return vec2(a,b);}
"""

VS = """#version 330
in vec3 in_p; in vec3 in_n; in vec2 in_uv;
in vec4 m0; in vec4 m1; in vec4 m2; in vec4 m3; in vec4 tint;
uniform mat4 uVP;
out vec3 vP; out vec3 vN; out vec2 vUV; out vec3 vO; out vec4 vT; out vec3 vTx; out vec3 vTy;
void main(){
 mat4 M=mat4(m0,m1,m2,m3);
 vec4 w=M*vec4(in_p,1.);
 vP=w.xyz; mat3 A=mat3(M);
 vN=mat3(cross(A[1],A[2]),cross(A[2],A[0]),cross(A[0],A[1]))*in_n;
 vUV=in_uv; vO=in_p; vT=tint; vTx=A[0]; vTy=A[1];
 gl_Position=uVP*w;
}"""

FS_BAYANG = """#version 330
in vec2 vUV; in vec4 vT; in vec3 vP; in vec3 vN; in vec3 vO; uniform int uPat; uniform sampler2D uTex; uniform float uIsi; uniform float uAlpha; out vec4 o;
void main(){ if(uAlpha*vT.a<.5) discard; if((uPat==4)&&vUV.x>uIsi) discard; o=vec4(1);} """

FS = """#version 330
in vec3 vP; in vec3 vN; in vec2 vUV; in vec3 vO; in vec4 vT; in vec3 vTx; in vec3 vTy;
layout(location=0) out vec4 o;
uniform vec3 uKam;
uniform vec3 uCol,uCol2,uEmi; uniform float uKasar,uLogam,uLapis,uSkala,uKain,uAlpha,uIsi,uRetak,uTembus,uCermin,uGelom,uRata; uniform vec3 uEmi2;
uniform int uPat;
uniform int uNL; uniform vec4 uLP[6]; uniform vec4 uLC[6]; uniform vec4 uLD[6]; uniform float uLI[6];
uniform int uNE; uniform vec4 uED[6]; uniform vec3 uEC[6]; uniform vec3 uLangit,uUfuk,uBawah;
uniform mat4 uSM[2]; uniform sampler2D uSh0,uSh1;
uniform sampler2D uPantul,uTex,uPetak; uniform vec2 uRes; uniform float uT,uAcak; uniform int uCerminLewat; uniform float uYcermin;
uniform vec4 uRiak[6]; uniform int uNRiak;
""" + BISING + """
vec3 lingkung(vec3 d,float r){
 float r2=r*r;
 vec3 c=mix(uUfuk,uLangit,smoothstep(-.02,.35+r,d.y));
 c=mix(uBawah,c,smoothstep(-.12-r*.6,.05+r*.4,d.y));
 for(int i=0;i<uNE;i++){float s=uED[i].w,s2=s/(1.+s*r2*.55);c+=uEC[i]*(s2/s*.6+.4*s2/s)*exp(s2*(dot(d,uED[i].xyz)-1.));}
 return c;}
float bayang(int k,vec3 p,vec3 n,vec3 l){
 vec4 q=uSM[k]*vec4(p+n*.02+l*.012,1.);vec3 s=q.xyz/q.w*.5+.5;
 if(q.w<0.||any(lessThan(s,vec3(0)))||any(greaterThan(s,vec3(1))))return 1.;
 vec2 ts=1./vec2(textureSize(uSh0,0));vec2 a=acak2(gl_FragCoord.xy,uAcak);float an=a.x*6.2832,sn=sin(an),cs=cos(an);float t=0.;
 for(int i=0;i<4;i++){float f=(float(i)+a.y)/4.;float g=float(i)*2.399;vec2 d=sqrt(f)*vec2(cos(g),sin(g))*2.2;d=vec2(d.x*cs-d.y*sn,d.x*sn+d.y*cs)*ts;
  float z=(k==0)?texture(uSh0,s.xy+d).r:texture(uSh1,s.xy+d).r;t+=step(s.z-.0006,z);}
 return t*.25;}
vec2 riak(vec2 p){vec2 g=vec2(0);
 for(int i=0;i<uNRiak;i++){vec2 d=p-uRiak[i].xy;float r=length(d)+1e-3;float u=uRiak[i].z;if(u<0.)continue;
  float f=u*2.6;float w=exp(-pow((r-f*.55)/(.35+f*.32),2.))*uRiak[i].w*exp(-u*.35);g+=d/r*cos(r*7.5-u*15.)*w;}
 return g;}
vec2 retak(vec3 p){ // jarak ke garis retakan voronoi
 vec3 b=floor(p),f=fract(p);float d1=9.,d2=9.;
 for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec3 g=vec3(x,y,z);vec3 c=b+g;
  vec3 r=g+.5+.42*sin(6.28*vec3(h3(c),h3(c+17.3),h3(c+41.7)))-f;float d=dot(r,r);if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}
 return vec2(sqrt(d2)-sqrt(d1),d1);}
void main(){
 if(uCerminLewat==1 && vP.y<uYcermin-.002) discard;
 vec3 V=normalize(uKam-vP); vec3 N=normalize(vN); if(dot(N,V)<0.&&uPat!=5&&uPat!=3) N=-N;
 vec3 alb=uCol; float ks=uKasar, lg=uLogam; vec3 emi=uEmi; float al=uAlpha*vT.a; float lapis=uLapis;
 float mlp=1.;
 if(uPat==1){ // marmer / gading
  float a=fbm(vO*uSkala+3.);float u=abs(fbm(vO*uSkala*1.7+a*2.5)-.5);float g=smoothstep(.0,.07,u);alb=mix(uCol2,uCol,g*.75+.25*smoothstep(.0,.3,a));ks*=.85+.4*a;}
 else if(uPat==2){ // kayu
  vec3 q=vO*uSkala;float r=length(q.xz+.35*vec2(fbm(q*.6),fbm(q*.6+9.)));float g=.5+.5*sin(r*26.+fbm(q*vec3(1,7,1))*5.);alb=mix(uCol,uCol2,g*.6+.35*fbm(q*vec3(30,2,30)));ks*=.8+.5*g;}
 else if(uPat==3){ // papan catur, x -4..4, z -4..4 (atau lantai luas kalau uSkala>1)
  vec2 q=vP.xz; vec2 s=floor(q+4.); vec2 f=fract(q+4.); float c=mod(s.x+s.y,2.);
  bool dlm=all(greaterThanEqual(s,vec2(0)))&&all(lessThan(s,vec2(8)));
  alb=mix(uCol,uCol2,c);
  if(uRata<.5){float a=fbm(vec3(q*2.3+c*7.,c*3.));float u=abs(fbm(vec3(q*3.1+a*2.,5.))-.5);alb*=.78+.35*a;alb=mix(alb*(c>.5?1.9:.72),alb,smoothstep(0.,.05,u));ks*=.7+.7*a;}
  else alb*=.93+.12*fbm(vec3(q*9.,1.));
  vec2 e=min(f,1.-f);float ln=min(e.x,e.y);
  if(uRata<.5)alb*=.35+.65*smoothstep(.0,.018,ln);
  if(dlm){vec4 h=texelFetch(uPetak,ivec2(s),0);float tp=smoothstep(.16,.0,ln);alb=mix(alb,h.rgb,clamp(h.a,0.,1.)*(uRata>.5?1.:.45));emi+=h.rgb*max(h.a,0.)*(uRata>.5?.35*(.8+.4*tp):.22+1.5*tp*tp);}
 }
 else if(uPat==4){ // teks / ikon berbasis jarak: tutup depan memakai uv, dinding uv.y<-0.5
  if(vUV.x>uIsi) discard;
  float tp=smoothstep(uIsi,uIsi-.06,vUV.x); 
  if(vUV.y>-.5){vec4 s=texture(uTex,vec2(vUV.x,vUV.y));vec2 px=1./vec2(textureSize(uTex,0));
   float dx=texture(uTex,vUV+vec2(px.x*1.5,0)).r-texture(uTex,vUV-vec2(px.x*1.5,0)).r;float dy=texture(uTex,vUV+vec2(0,px.y*1.5)).r-texture(uTex,vUV-vec2(0,px.y*1.5)).r;
   float d=(s.r-.5)*2.; // 0 tepi .. 1 dalam
   vec3 T=normalize(vTx),B=normalize(vTy);
   float bv=smoothstep(uSkala,.0,d);N=normalize(N-(T*dx+B*dy)*bv*18.);
   if(uRetak>0.){ // garis luar ikon + detail dalam di kanal g
     float tepi=smoothstep(uRetak,uRetak*.55,d);tepi=max(tepi,smoothstep(.35,.65,s.g));alb=mix(alb,uCol2,tepi);
     float sisi=smoothstep(.48,.53,s.b);alb*=mix(1.,.8,sisi*(1.-tepi));}
  } else {alb=uCol2;}
  emi=mix(emi*2.5+emi,emi,tp);
 }
 else if(uPat==5){ // air
  vec2 q=vP.xz;vec2 g=vec2(0);float a=1.;for(int i=0;i<4;i++){float k=float(i);vec2 d=vec2(cos(k*2.1+.4),sin(k*2.1+.4));float fr=(.55+k*.62)*uSkala;float ph=dot(q,d)*fr+uT*(.7+.3*k)+2.*bising(vec3(q*.45*uSkala,k));g+=d*cos(ph)*a*.5;a*=.72;}
  g*=uGelom;g+=riak(q)*.55;N=normalize(vec3(-g.x*.16,1.,-g.y*.16));}
 else if(uPat==7){ // jendela lengkung bercahaya: uv 0..1
  vec2 u=vUV; float bk=0.;float y=u.y*uSkala; float t=min(1.,max(0.,(y-(uSkala-.5))*2.));float w=.5*sqrt(max(0.,1.-t*t));float dt=w-abs(u.x-.5);if(dt<0.)discard;
  bk=max(bk,smoothstep(.045,.03,dt));bk=max(bk,smoothstep(.045,.03,u.y*uSkala));
  float mx=abs(fract(u.x*4.+.5)-.5)/4.,my=abs(fract(y*3.+.5)-.5)/3.;bk=max(bk,smoothstep(.012,.006,min(mx,my)));
  if(abs(length(vec2(u.x-.5,y-(uSkala-.5)))-.26)<.012)bk=1.;
  float kb=fbm(vec3(u*vec2(3.,3.*uSkala),uT*.03+2.));emi=mix(uEmi*(.35+1.1*kb)*(.45+.75*u.y),vec3(0),bk);emi+=uEmi2*exp(-60.*dot(u-vec2(.62,.72),(u-vec2(.62,.72))*vec2(1.,uSkala*uSkala)))*(1.-bk)*4.;alb=uCol*bk;lg=bk*.8;ks=mix(.15,.4,bk);}
 else if(uPat==8){ // kain beludru, uv.y 0 di bawah
  float h=smoothstep(.019,.015,vUV.y)+smoothstep(.032,.030,abs(vUV.y-.052))*smoothstep(.0,.004,abs(vUV.y-.052)-.0265)+smoothstep(.02,.015,abs(vUV.y-.978));alb=mix(uCol,uCol2,clamp(h,0.,1.));lg=mix(uLogam,1.,clamp(h,0.,1.));ks=mix(ks,.3,clamp(h,0.,1.));alb*=.85+.3*bising(vP*vec3(90,90,90));}
 else if(uPat==9){ // batu tembok
  vec2 q=(abs(N.y)>.7)?vP.xz:(abs(N.x)>.7?vP.zy:vP.xy);q*=uSkala;float r=floor(q.y);q.x+=mod(r,2.)*.5+.2*h1(r);vec2 f=fract(q*vec2(.5,1.));vec2 id=floor(q*vec2(.5,1.));
  float e=min(min(f.x,1.-f.x)*2.,min(f.y,1.-f.y));float a=fbm(vP*2.7);alb=mix(uCol2,uCol,smoothstep(.02,.09,e))*(.65+.5*h1(id.x*3.1+id.y*17.))*(.6+.8*a);ks*=.8+.4*a;}
 else if(uPat==10){ // nyala api lilin / cahaya: uv y ke atas
  vec2 u=vUV*2.-1.;float yy=vUV.y;float w=.55*sqrt(max(0.,yy*3.))*exp(-yy*2.)*1.6;float g=smoothstep(w,w*.2,abs(u.x+.12*sin(uT*9.+vT.r*40.+yy*5.)*yy));float a=g*smoothstep(1.,.55,yy)*smoothstep(.0,.06,yy);emi=uEmi*a;al*=a;alb=vec3(0);}
 else if(uPat==11){ // lukisan/foto: ambil tekstur warna
  vec4 s=texture(uTex,vUV);alb=s.rgb*uCol;emi=s.rgb*uEmi;al*=s.a;}
 if(uRetak>0.&&uPat!=4){vec2 r=retak(vO*uTembus);float g=smoothstep(.10*uRetak,.03*uRetak,r.x);float gate=smoothstep(.35,.5,fbm(vO*2.2+4.)+.45*(uRetak-1.));g*=gate;alb=mix(alb,alb*.12,g);emi+=uEmi2*g*(.7+.5*sin(uT*3.+vO.y*6.));lapis*=1.-g;}
 alb*=vT.rgb; emi*=vT.rgb;
 if(uRata>.5&&uPat!=4&&uPat!=3) {}
 vec3 R=reflect(-V,N); float nv=max(dot(N,V),.001);
 ks=clamp(ks,.04,1.); vec3 F0=mix(vec3(.04),alb,lg);
 vec3 c=vec3(0); vec3 F1=max(F0,vec3(.30*uCermin*uCermin));
 for(int i=0;i<uNL;i++){
  vec3 L=uLP[i].xyz-vP;float d2=dot(L,L);float d=sqrt(d2);L/=d;float nl=dot(N,L);float wrap=uKain>0.?.25:.12;float dif=max(0.,(nl+wrap)/(1.+wrap));if(dif<=0.)continue;
  float at=1./(d2+uLP[i].w*uLP[i].w+.01);
  if(uLD[i].w>-1.5){float ca=dot(-L,uLD[i].xyz);at*=smoothstep(uLD[i].w,uLI[i],ca);if(at<=0.)continue;}
  int k=int(uLC[i].w);float sh=(k>=0&&uCerminLewat==0)?bayang(k,vP,N,L):1.;
  vec3 H=normalize(L+V);float nh=max(dot(N,H),0.),vh=max(dot(V,H),0.);nl=max(nl,0.);
  float a=max(ks*ks,uLP[i].w/d*.35);float a2=a*a;float D=a2/(3.1416*pow(nh*nh*(a2-1.)+1.,2.));float kk=(ks+1.)*(ks+1.)/8.;float G=1./((nv*(1.-kk)+kk)*(nl*(1.-kk)+kk)*4.+1e-4);
  vec3 F=F0+(1.-F0)*pow(1.-vh,5.);
  vec3 s=F*min(D*G,40.)*nl;
  if(lapis>0.){float b2=.010;float D2=b2/(3.1416*pow(nh*nh*(b2-1.)+1.,2.));s+=lapis*(.04+.96*pow(1.-vh,5.))*min(D2*.25,14.)*nl;}
  vec3 df=alb*(1.-lg)*dif/3.1416; if(uKain>0.)df+=uKain*alb*pow(1.-nv,2.5)*(.3+.7*dif)*.9;
  c+=(df+s)*uLC[i].rgb*at*sh;}
 // lingkungan
 vec3 amb=lingkung(N,1.)*alb*(1.-lg)*.55;
 vec4 rr=ks*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a4=min(rr.x*rr.x,exp2(-9.28*nv))*rr.x+rr.y;vec2 ab=vec2(-1.04,1.04)*a4+rr.zw;
 vec3 sp=lingkung(R,ks);
 if(uCermin>0.&&uCerminLewat==0){vec2 j=(acak2(gl_FragCoord.xy,uAcak+.5)-.5);vec2 suv=gl_FragCoord.xy/uRes+N.xz*vec2(.55,.8)*(uPat==5?1.:.35)+j*ks*vec2(.05,.16);vec3 p=texture(uPantul,clamp(suv,.002,.998)).rgb;sp=mix(sp,p,uCermin);}
 c+=amb+sp*(F1*ab.x+ab.y)*(uPat==5?1.6:1.);
 if(lapis>0.)c+=lapis*lingkung(R,.08)*(.04+.96*pow(1.-nv,5.));
 if(uTembus>0.&&uRetak<=0.){ // gading, lilin: cahaya merembes di tepi
  c+=uTembus*alb*lingkung(-V,1.)*pow(1.-nv,2.)*.8;}
 if(uRata>.5)c=mix(c,alb*(.25+.75*clamp(dot(c,vec3(.33))/max(dot(alb,vec3(.33)),.02),0.,1.6)),.65);
 c+=emi;
 o=vec4(min(c,vec3(60.)),al);
 if(uAlpha<1.&&uPat!=10&&uPat!=11){float f=.04+.96*pow(1.-nv,4.);o.a=clamp(al+f,0.,1.);}
}"""

VS_LATAR = """#version 330
in vec2 in_p; out vec2 vUV; void main(){vUV=in_p*.5+.5;gl_Position=vec4(in_p,.99999,1);}"""

FS_LATAR = """#version 330
in vec2 vUV; out vec4 o; uniform mat4 uIVP; uniform vec3 uKam; uniform vec3 uLangit,uUfuk,uBawah; uniform int uNE; uniform vec4 uED[6]; uniform vec3 uEC[6]; uniform float uT; uniform float uBintang,uAwan; uniform vec4 uBulan; uniform vec3 uBulanW;
""" + BISING + """
void main(){vec4 a=uIVP*vec4(vUV*2.-1.,1,1);vec3 d=normalize(a.xyz/a.w-uKam);
 vec3 c=mix(uUfuk,uLangit,smoothstep(-.02,.4,d.y));c=mix(uBawah,c,smoothstep(-.1,.03,d.y));
 if(uAwan>0.){vec3 q=d/(abs(d.y)+.22);float n=fbm(vec3(q.x*1.3+uT*.03,q.z*1.3,uT*.02));float m=smoothstep(.42,.8,n)*uAwan;c=mix(c,c*.25+uUfuk*1.4*pow(n,2.),m);}
 if(uBulan.w>0.){float k=dot(d,uBulan.xyz);float r=uBulan.w;float e=smoothstep(cos(r),cos(r*.965),k);float t=.35+1.0*smoothstep(.25,.75,fbm(d*17.+2.));c=mix(c,uBulanW*t,e);c+=uBulanW*.12*exp((k-1.)*160.)+uBulanW*.014*exp((k-1.)*18.);}
 if(uBintang>0.){vec3 g=floor(d*150.);float h=h3(g+3.1);vec3 f=fract(d*150.)-.5;c+=uBintang*step(.9965,h)*smoothstep(.35,.0,length(f))*(.5+.5*sin(uT*4.+h*900.))*1.6*smoothstep(-.02,.2,d.y);}
 o=vec4(c,1);}"""

VS_PART = """#version 330
in vec2 in_p; in vec4 q0; in vec4 q1; uniform mat4 uVP; uniform vec3 uKn,uAt; out vec2 vU; out vec4 vC;
// q0: pos, ukuran ; q1: warna, sudut(+100 = bulat lembut)
void main(){float a=q1.w;vec2 e=in_p; vec2 r=vec2(e.x*cos(a)-e.y*sin(a),e.x*sin(a)+e.y*cos(a));vU=in_p;vC=vec4(q1.rgb,1);
 gl_Position=uVP*vec4(q0.xyz+(uKn*r.x+uAt*r.y)*q0.w,1);}"""
FS_PART = """#version 330
in vec2 vU; in vec4 vC; out vec4 o; uniform int uJenis; 
void main(){float r=length(vU);float a;
 if(uJenis==0)a=pow(max(0.,1.-r),2.2);                         // titik cahaya lembut
 else if(uJenis==1)a=pow(max(0.,1.-abs(vU.y)*7.),2.)*pow(max(0.,1.-abs(vU.x)),1.4); // garis percik
 else if(uJenis==2){a=smoothstep(1.,.92,r)*smoothstep(.70,.9,r);}   // cincin
 else {float s=pow(max(0.,1.-abs(vU.x*vU.y)*60.),3.)*pow(max(0.,1.-r),2.);a=s+pow(max(0.,1.-r*3.),2.);} // bintang silau
 if(a<=.002)discard;o=vec4(vC.rgb*a,0);}"""

VS_LAYAR = """#version 330
in vec2 in_p; out vec2 vUV; void main(){vUV=in_p*.5+.5;gl_Position=vec4(in_p,0,1);}"""

FS_SUSUN = """#version 330
in vec2 vUV; out vec4 o; uniform sampler2D uW,uZ,uSh0; uniform mat4 uIVP,uVP; uniform mat4 uSM0; uniform vec3 uKam,uMaju; uniform vec2 uRes; uniform float uAcak;
uniform vec4 uKabut; uniform float uSinar; uniform vec4 uL0P,uL0C,uL0D; uniform float uL0I; uniform float uAO;
uniform float uFokus,uBuka,uJauh; uniform int uNL; uniform vec4 uLP[6]; uniform vec4 uLC[6]; uniform vec4 uLD[6];
""" + BISING + """
vec3 pos(vec2 u,float z){vec4 a=uIVP*vec4(u*2.-1.,z*2.-1.,1);return a.xyz/a.w;}
float ke(vec2 u){float z=texture(uZ,u).r;vec3 p=pos(u,z);return dot(p-uKam,uMaju);}
void main(){
 vec2 a=acak2(gl_FragCoord.xy,uAcak);
 float z=texture(uZ,vUV).r;vec3 P=pos(vUV,z);float j=dot(P-uKam,uMaju);
 vec3 c=texture(uW,vUV).rgb;
 if(uBuka>0.){ // lensa: kumpulkan tetangga sesuai lingkar kabur
  float coc=clamp(abs(j-uFokus)/max(j,.05)*uBuka,0.,.06);vec3 s=c;float w=1.;float mx=max(coc,.004+uBuka*.10);
  for(int i=0;i<7;i++){float r=sqrt((float(i)+a.x)/7.)*mx;float g=(float(i)*2.39996+a.y*6.2832);vec2 u=vUV+vec2(cos(g),sin(g)*uRes.x/uRes.y)*r;
   float jj=ke(u);float cc=clamp(abs(jj-uFokus)/max(jj,.05)*uBuka,0.,.06);if(jj>j)cc=min(cc,coc*1.2);float ww=smoothstep(r*.92-.0012,r*1.05,cc+.0006);vec3 t=min(texture(uW,u).rgb,vec3(18.));ww*=1.+.18*dot(t,vec3(.33));s+=t*ww;w+=ww;}
  c=s/w;}
 if(uAO>0.&&z<.9999){float oc=0.;for(int i=0;i<5;i++){float r=(float(i)+a.y)/5.*.45/max(j,.4);float g=float(i)*2.39996+a.x*6.2832;vec2 u=vUV+vec2(cos(g),sin(g)*uRes.x/uRes.y)*r;float jj=ke(u);float d=j-jj;oc+=smoothstep(.015,.10,d)*smoothstep(.9,.25,d);}c*=1.-uAO*oc/5.;}
 float D=min(length(P-uKam),uJauh);vec3 rd=normalize(P-uKam);
 if(uKabut.w>0.){float f=1.-exp(-uKabut.w*D);c=mix(c,uKabut.rgb,f);
  // sinar pekat dari lampu 0 (bayangan ikut terlihat di udara)
  if(uSinar>0.){vec3 s=vec3(0);float N=6.;for(float i=0.;i<N;i++){float t=(i+a.x)/N;t=t*t*D;float dt=2.*sqrt(t/D)*D/N;vec3 p=uKam+rd*t;vec3 L=uL0P.xyz-p;float d=length(L);L/=d;float at=1./(d*d+1.);if(uL0D.w>-1.5)at*=smoothstep(uL0D.w,uL0I,dot(-L,uL0D.xyz));
    if(at>0.){vec4 q=uSM0*vec4(p,1);vec3 u=q.xyz/q.w*.5+.5;if(all(greaterThan(u,vec3(0)))&&all(lessThan(u,vec3(1))))at*=step(u.z,texture(uSh0,u.xy).r);
     float ph=.35+.9*pow(max(0.,.5+.5*dot(rd,L)),6.);s+=uL0C.rgb*at*ph*dt;}}
   c+=s*uSinar*uKabut.w*.30;}
  // halo lampu titik lain
  for(int i=0;i<uNL;i++){if(uLD[i].w>-1.5)continue;vec3 q=uKam-uLP[i].xyz;float b=dot(rd,q),cc=dot(q,q);float s=1./sqrt(max(cc-b*b,.02));float l=s*(atan((D+b)*s)-atan(b*s));c+=uLC[i].rgb*l*uKabut.w*.05;}
 }
 o=vec4(min(c,vec3(60.)),1);}"""

FS_SALIN = """#version 330
in vec2 vUV; out vec4 o; uniform sampler2D uW; uniform float uK; void main(){o=vec4(texture(uW,vUV).rgb*uK,1);}"""

FS_TURUN = """#version 330
in vec2 vUV; out vec4 o; uniform sampler2D uW; uniform vec2 uPx; uniform float uBatas;
void main(){vec3 c=vec3(0);c+=texture(uW,vUV).rgb*4.;c+=texture(uW,vUV+uPx*vec2(1,1)).rgb;c+=texture(uW,vUV+uPx*vec2(-1,1)).rgb;c+=texture(uW,vUV+uPx*vec2(1,-1)).rgb;c+=texture(uW,vUV+uPx*vec2(-1,-1)).rgb;c/=8.;
 if(uBatas>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(uBatas*.6,uBatas*2.,l);c=min(c,vec3(12.));}o=vec4(c,1);}"""
FS_NAIK = """#version 330
in vec2 vUV; out vec4 o; uniform sampler2D uW; uniform vec2 uPx;
void main(){vec3 c=vec3(0);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){float w=(x==0?2.:1.)*(y==0?2.:1.);c+=w*texture(uW,vUV+uPx*vec2(x,y)).rgb;}o=vec4(c/16.,1);}"""
FS_GARIS = """#version 330
in vec2 vUV; out vec4 o; uniform sampler2D uW; uniform float uPx;
void main(){vec3 c=vec3(0);float w=0.;for(int i=-14;i<=14;i++){float k=exp(-abs(float(i))*.17);c+=k*texture(uW,vUV+vec2(float(i)*uPx,0)).rgb;w+=k;}o=vec4(c/w,1);}"""

FS_AKHIR = """#version 330
in vec2 vUV; out vec4 o; uniform sampler2D uW,uB,uG,uS2; uniform vec2 uRes; uniform float uT;
uniform float uPajan,uMekar,uGaris,uVinyet,uBulir,uCA,uJenuh,uKontras,uSabet,uLebur; uniform vec3 uKilat,uBayangW,uTerangW,uGarisW,uTintaW; uniform float uTinta; uniform vec2 uSabetA; uniform float uHitam;
""" + BISING + """
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 amb(vec2 u){vec3 c;vec2 d=(u-.5)*uCA;
 if(uSabet>0.){vec3 s=vec3(0);for(int i=0;i<12;i++){float k=(float(i)+h1(dot(u,vec2(913.1,317.7))+uT))/12.-.5;s+=texture(uW,abs(1.-abs(1.-(u+uSabetA*uSabet*k)))).rgb;}c=s/12.;}
 else {c.r=texture(uW,u+d).r;c.g=texture(uW,u).g;c.b=texture(uW,u-d).b;}
 return c;}
void main(){vec2 u=vUV;vec3 c=amb(u);
 c+=texture(uB,u).rgb*uMekar; c+=texture(uG,u).rgb*uGaris*uGarisW;
 if(uLebur>0.)c=mix(c,texture(uS2,u).rgb,uLebur);
 c*=uPajan; vec2 q=(u-.5)*vec2(1.,1.15);c*=1.-uVinyet*smoothstep(.18,.85,length(q));
 c=aces(c);
 float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uJenuh);
 c=mix(c,c*c*(3.-2.*c),uKontras);
 c=mix(c+uBayangW*(1.-l)*(1.-l),c*uTerangW,smoothstep(0.,1.,l));
 if(uTinta>0.){float n=fbm(vec3(u*vec2(3.,5.),7.))+.25*fbm(vec3(u*22.,2.));float e=length((u-.5)*vec2(1.,1.5));float m=smoothstep(uTinta*1.5-.06,uTinta*1.5-.1,e+n*.55-.3);c=mix(c,uTintaW*(.8+.3*n),m);}
 c=mix(c,uKilat,0.)+uKilat; c*=1.-uHitam;
 c=pow(max(c,0.),vec3(1./2.2)); 
 float g=h3(vec3(gl_FragCoord.xy*.71,uT*61.))-.5;c+=g*uBulir*(1.-.6*l);
 o=vec4(c,1);}"""
