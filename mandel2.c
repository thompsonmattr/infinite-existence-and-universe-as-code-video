// perturbation + rebasing, AVX-512, log-polar strip, smooth + stripe + normal shading
#include <immintrin.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef __m512d V; 
#define S(x) _mm512_set1_pd(x)
static void pal(double h,double*o){ // cyclic film palette
 static const double K[7][3]={{.012,.030,.055},{.03,.13,.20},{.16,.42,.50},{.88,.86,.78},{1.0,.62,.24},{.62,.17,.05},{.09,.025,.03}};
 h-=floor(h); h*=7; int i=(int)h; double f=h-i; f=f*f*(3-2*f); for(int k=0;k<3;k++) o[k]=K[i%7][k]*(1-f)+K[(i+1)%7][k]*f; }
int main(int c,char**a){ // orbit.bin N W ss row0 row1 R0 maxit out
 int N=atoi(a[2]),W=atoi(a[3]),ss=atoi(a[4]); long r0=atol(a[5]),r1=atol(a[6]); double R0=atof(a[7]); int M=atoi(a[8]);
 double*Z=aligned_alloc(64,16*(N+8)); FILE*f=fopen(a[1],"rb"); if(fread(Z,16,N,f)!=(size_t)N)return 1; fclose(f);
 int w=W*ss; double lr=2*M_PI/w; float*acc=malloc(sizeof(float)*3*W); unsigned char*out=malloc(3*W); FILE*g=fopen(a[9],"wb"); unsigned char*mk=0; if(c>10){ long n=(r1/8-r0/8+1)*(W/8); mk=malloc(n); FILE*q=fopen(a[10],"rb"); if(fread(mk,1,n,q)!=(size_t)n) return 2; fclose(q); }
 for(long R=r0;R<r1;R++){ memset(acc,0,sizeof(float)*3*W);
  for(int s=0;s<ss;s++){ double rad=R0*exp(-((R*ss+s)+.5)*lr);
   for(int x=0;x<w;x+=8){ if(mk){ unsigned char*mr=mk+(R/8-r0/8)*(W/8); if(mr[x/ss/8]&&mr[(x+7)/ss/8]){ for(int k=0;k<8;k++){int px=(x+k)/ss;acc[px*3]+=.004;acc[px*3+1]+=.006;acc[px*3+2]+=.010;} continue; } } double cx[8],cy[8]; for(int k=0;k<8;k++){double t=(x+k+.5)*lr;cx[k]=rad*cos(t);cy[k]=rad*sin(t);} 
    V dcx=_mm512_loadu_pd(cx),dcy=_mm512_loadu_pd(cy),dx=S(0),dy=S(0),ex=S(0),ey=S(0),st=S(0),sp=S(0),X=S(0),Y=S(0),cnt=S(0),r2=S(0),PX=S(9),PY=S(9); int nxt=16; __mmask8 in=0; int peri=rad>2e-8; V eps=S(1e-17);
    __m512i idx=_mm512_setzero_si512(); __mmask8 al=0xff; const __m512i one=_mm512_set1_epi64(1),lim=_mm512_set1_epi64(N-2);
    for(int n=0;n<M&&al;n++){
     __m512i i2=_mm512_slli_epi64(idx,1); V zx=_mm512_i64gather_pd(i2,Z,8),zy=_mm512_i64gather_pd(i2,Z+1,8);
     // derivative: e = 2 z e + 1 (z full)
     V fx=_mm512_add_pd(zx,dx),fy=_mm512_add_pd(zy,dy);
     V nx=_mm512_fmadd_pd(S(2),_mm512_fmsub_pd(fx,ex,_mm512_mul_pd(fy,ey)),S(1)),ny=_mm512_mul_pd(S(2),_mm512_fmadd_pd(fx,ey,_mm512_mul_pd(fy,ex)));
     ex=_mm512_mask_mov_pd(ex,al,nx);ey=_mm512_mask_mov_pd(ey,al,ny);
     // d = (2Z+d) d + dc
     V tx=_mm512_fmadd_pd(S(2),zx,dx),ty=_mm512_fmadd_pd(S(2),zy,dy);
     V qx=_mm512_add_pd(_mm512_fmsub_pd(tx,dx,_mm512_mul_pd(ty,dy)),dcx),qy=_mm512_add_pd(_mm512_fmadd_pd(tx,dy,_mm512_mul_pd(ty,dx)),dcy);
     dx=_mm512_mask_mov_pd(dx,al,qx);dy=_mm512_mask_mov_pd(dy,al,qy); idx=_mm512_mask_add_epi64(idx,al,idx,one);
     i2=_mm512_slli_epi64(idx,1); zx=_mm512_i64gather_pd(i2,Z,8);zy=_mm512_i64gather_pd(i2,Z+1,8);
     fx=_mm512_add_pd(zx,dx);fy=_mm512_add_pd(zy,dy); V x2=_mm512_mul_pd(fx,fx),y2=_mm512_mul_pd(fy,fy),m2=_mm512_add_pd(x2,y2);
     X=_mm512_mask_mov_pd(X,al,fx);Y=_mm512_mask_mov_pd(Y,al,fy);r2=_mm512_mask_mov_pd(r2,al,m2);cnt=_mm512_mask_add_pd(cnt,al,cnt,S(1));
     V iv=_mm512_div_pd(S(1),_mm512_add_pd(m2,S(1e-300))); V s2=_mm512_mul_pd(_mm512_mul_pd(S(2),_mm512_mul_pd(fx,fy)),iv),c2=_mm512_mul_pd(_mm512_sub_pd(x2,y2),iv);
     V s4=_mm512_mul_pd(S(2),_mm512_mul_pd(s2,c2)); sp=_mm512_mask_mov_pd(sp,al,st); st=_mm512_mask_add_pd(st,al,st,_mm512_fmadd_pd(S(.5),s4,S(.5)));
     al&=_mm512_cmp_pd_mask(m2,S(1e6),_CMP_LT_OQ);
     if(peri){ V a1=_mm512_sub_pd(fx,PX),b1=_mm512_sub_pd(fy,PY); __mmask8 h=al&_mm512_cmp_pd_mask(_mm512_fmadd_pd(a1,a1,_mm512_mul_pd(b1,b1)),eps,_CMP_LT_OQ); in|=h; al&=~h; if(n==nxt){PX=fx;PY=fy;nxt*=2;} }
     // rebase
     V d2=_mm512_fmadd_pd(dx,dx,_mm512_mul_pd(dy,dy)); __mmask8 rb=al&(_mm512_cmp_pd_mask(m2,d2,_CMP_LT_OQ)|_mm512_cmpge_epi64_mask(idx,lim));
     dx=_mm512_mask_mov_pd(dx,rb,fx);dy=_mm512_mask_mov_pd(dy,rb,fy);idx=_mm512_mask_mov_epi64(idx,rb,_mm512_setzero_si512());
    }
    double vx[8],vy[8],vr[8],vn[8],vex[8],vey[8],vs[8],vp[8]; _mm512_storeu_pd(vx,X);_mm512_storeu_pd(vy,Y);_mm512_storeu_pd(vr,r2);_mm512_storeu_pd(vn,cnt);_mm512_storeu_pd(vex,ex);_mm512_storeu_pd(vey,ey);_mm512_storeu_pd(vs,st);_mm512_storeu_pd(vp,sp);
    for(int k=0;k<8;k++){ int px=(x+k)/ss; double col[3]={.004,.006,.010};
     if(vr[k]>=1e6){ double lg=.5*log(vr[k]); double fr=1-log2(lg/log(1e3)); double mu=vn[k]+fr; if(fr<0)fr=0;if(fr>1)fr=1;
      double sa=vn[k]>1?(vs[k]/vn[k])*fr+(vp[k]/(vn[k]-1))*(1-fr):.5;
      double de2=vex[k]*vex[k]+vey[k]*vey[k]; double ux=(vx[k]*vex[k]+vy[k]*vey[k])/de2,uy=(vy[k]*vex[k]-vx[k]*vey[k])/de2; double ul=hypot(ux,uy)+1e-300; 
      double dist=2*sqrt(vr[k])*lg/sqrt(de2); double pxs=rad*lr*ss; double e=dist/pxs; 
      // rotate normal so light is fixed on screen
      double nx=ux/ul,ny=uy/ul; double li=(nx*.55+ny*.62+1.05)/(1.05+.83); 
      pal(.115*log2(mu+2.)*1.9+.06*sqrt(mu)*.35+.10*sa,col); double sh=(.30+1.05*li)*(.55+.9*sa); double ed=e<1.2?e/1.2:1; sh*=.10+.90*sqrt(ed);
      double hi=pow(li,14)*.35; for(int q=0;q<3;q++) col[q]=col[q]*sh+hi*(q==0?1.:q==1?.92:.8);
     }
     for(int q=0;q<3;q++) acc[px*3+q]+=col[q]; } } }
  for(int i=0;i<3*W;i++){double v=acc[i]/(ss*ss); v=v/(1+.18*v); out[i]=(unsigned char)(255*pow(fmin(v,1),1/2.2)+.5);} fwrite(out,3,W,g); }
 fclose(g); return 0; }
