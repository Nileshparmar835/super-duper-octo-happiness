"""Wet surfaces, participating media and HDR finishing for the coaster renderer."""
import cv2
import numpy as np

declarations="""
uniform sampler2DArray albedoR, normalM;
uniform sampler2D reflected, skyLight;
uniform float softness, environment, reflection, volume;
uniform vec2 viewport;
uniform float planeY, clockTime;
uniform int mirrorPass;
uniform mat4 sun;
"""
brdf="""
vec3 radiance(vec3 dir,float lod){
    vec2 uv=vec2(atan(dir.z,dir.x)/6.2831853,asin(clamp(dir.y,-1.,1.))/3.14159265)+.5;
    return max(textureLod(skyLight,uv,lod).rgb,vec3(0.));
}
vec3 ggx(vec3 n, vec3 v, vec3 l, vec3 albedo,float roughness,float metal){
    vec3 h=normalize(l+v);
    float ndh=max(0.,dot(n,h)),ndv=max(.025,dot(n,v)),ndl=max(.001,dot(n,l));
    float a=max(.04,roughness*roughness);
    float denom=ndh*ndh*(a*a-1.)+1.;
    float D=a*a/(3.14159*denom*denom);
    float k=pow(roughness+1.,2.)*.125;
    float G=(ndv/(ndv*(1.-k)+k))*(ndl/(ndl*(1.-k)+k));
    vec3 f0=mix(vec3(.04),albedo*albedo,metal);
    vec3 F=f0+(1.-f0)*pow(1.-clamp(dot(v,h),0.,1.),5.);
    return min(vec3(2.4),D*G*F/(4.*ndv*ndl))*ndl;
}
vec3 mist(vec3 origin,vec3 dir,float distanceToSurface){
    float len=min(19.,distanceToSurface);
    float dt=len/10.;
    vec3 scatter=vec3(0.);
    vec3 lamp=shot<7.5?vec3(-1.94,3.24,-2.12):vec3(-2.33,3.16,-3.6);
    vec3 lamp2=shot<7.5?vec3(1.7,3.24,.55):vec3(2.53,3.16,-5.8);
    for(int j=0;j<10;j++){
        vec3 w=origin+dir*(float(j)+.5)*dt;
        vec3 lp=(sun*vec4(w,1.)).xyz*.5+.5;
        float visible=step(lp.z-.002,textureLod(depth,lp.xy,0.).r);
        float density=exp(-max(0.,w.y)*.37)*(.6+.6*noise(w.xz*.48+vec2(w.y*.2,.13*clockTime)));
        if(night<.5){
            scatter+=dt*density*vec3(.011,.009,.006)*(.18+.82*visible);
            continue;
        }
        float radius=max(.02,lamp.y-w.y)*.54+.12;
        float r=min(length(w.xz-lamp.xz),length(w.xz-lamp2.xz));
        float cone=(1.-smoothstep(radius*.12,radius,r))*step(w.y,lamp.y);
        scatter+=dt*density*(vec3(.007,.012,.027)*(.28+.72*visible)+vec3(.21,.112,.043)*cone);
    }
    return scatter;
}
"""
material_code="""
  vec3 absN=abs(n);
  vec3 axis=absN.y>.63?vec3(1,0,0):vec3(0,1,0);
  vec3 B=normalize(cross(n,axis)),T=cross(B,n);
  vec2 coords=absN.y>.63?P.xz:(absN.x>.63?P.yz:P.xy);
  bool pavement=(shot==21.||shot==22.)&&P.y<.14&&n.y>.65;
  bool slab=abs(base.r-base.g)<.047&&base.r>.43&&base.r<.66&&P.y<.41;
  bool wood=base.r>base.b*1.23 && base.g>base.b*1.1;
  bool glass=alpha<.9 || (base.b>base.r*1.45&&base.g>base.r&&P.y>.8&&P.y<1.21&&(shot==21.||shot==22.));
  bool isSteel=abs(base.r-base.g)<.095&&base.r<.46&&P.y>.07;
  float layer=glass?3.:(pavement?1.:(slab?0.:(isSteel?2.:4.)));
  vec3 tc=vec3(coords*(pavement?.48:1.15),layer);
  vec4 ar=texture(albedoR,tc),nm=texture(normalM,tc);
  float metal=nm.a,rough=ar.a;
  if(base.g>base.r*1.12 && !glass){metal=0.;rough=.92;}
  vec3 bump=nm.xyz*2.-1.;
  n=normalize(n*bump.z+(T*bump.x+B*bump.y)*.68);
  base*=ar.rgb*1.085;
  if(isSteel)base+=vec3(.21,.058,.011)*max(0.,.8-metal);
  if(glass)base=mix(base,vec3(.35,.59,.74),pow(1.-abs(dot(n,normalize(v))),2.)*.65);
"""
surface_finish="""
  vec3 viewDir=normalize(v);
  vec3 env=mix(vec3(.09,.10,.13),vec3(.31,.42,.58),smoothstep(-.3,.6,reflect(-viewDir,n).y));
  vec3 skySpec=radiance(reflect(-viewDir,n),rough*6.);
  env=mix(env,skySpec/(1.+.24*skySpec),environment);
  vec3 diffuse=sqrt(radiance(n,6.));
  col+=environment*base*(1.-metal)*(diffuse-vec3(mix(.60,.29,night)))*.72;
  col+=env*(metal*.37+(glass?.36:0.))*(1.-rough);
  col+=ggx(n,viewDir,key,base,rough,metal)*sunlit*mix(.83,.32,night);
  if(night>.5){
    col+=ggx(n,viewDir,normalize(spot-P),base,rough,metal)*vec3(1.,.64,.26)*lam;
  }
    if(reflection>0. && mirrorPass==0 && abs(P.y-planeY)<.021 && N.y>.9){
      float pools=smoothstep(.31,.68,noise(P.xz*1.31)+.19*noise(P.xz*6.));
      float fres=pow(1.-clamp(viewDir.y,0.,1.),3.);
      vec2 ripple=vec2(noise(P.xz*12.+clockTime),noise(P.zx*16.-clockTime))-.5;
      vec2 coord=gl_FragCoord.xy/viewport+ripple*.004;
      vec3 bounce=texture(reflected,coord).rgb;
      col=mix(col*(1.-.17*min(1.,reflection)),bounce,clamp(reflection*(.065+.49*pools+.16*fres),0.,.92));
    }
"""
lighting="""
 if(C.w>1.5)col*=night>.5?4.1:2.85;
 else if(C.w>.5 && mapped==0 && shot!=31.)col*=night>.5?3.3:1.9;
 if(shot>=5.&&shot<=7.&&mapped==1&&C.w>.5&&abs(P.z+2.75)<.04){
   col*=base.r>base.g*1.6?vec3(2.45,.94,.67):vec3(1.03,.99,.92);
 }
 if(volume>0.&&mirrorPass==0)col+=volume*(C.w>.5?.35:1.)*mist(eye,-v/d,d);
"""

def finish(img,sky,shot,seconds,projection,plane,fx,night):
    h,w=img.shape[:2]
    rgb=img[:,:,:3][:,:,::-1].copy()
    transparent=img[:,:,3]<.01
    rgb[transparent]+=sky[transparent]/255.
    small=cv2.resize(np.maximum(rgb-1.,0.),(w//3,h//3),interpolation=cv2.INTER_AREA)
    bright=cv2.GaussianBlur(small,(0,0),max(1.,w/260))
    wide=cv2.GaussianBlur(small,(0,0),max(2.,w/76))
    rgb+=cv2.resize(.58*bright+.36*wide,(w,h))
    rgb*=2.**fx['exposure']
    luma=rgb@np.array([.0722,.7152,.2126],dtype='f')
    rgb=luma[...,None]+(rgb-luma[...,None])*fx['saturation']
    # Soft highlight shoulder and a cool shadow / warm highlight split.
    rgb*=np.array([1.09,1.015,.992] if night else [1.014,1.,1.025],dtype='f')
    rgb=np.maximum(0.,(rgb-.38)*fx['contrast']+.38)
    high=np.maximum(0.,rgb-.79)
    rgb=np.minimum(rgb,.79)+.21*high/(.21+high)
    pic=np.clip(rgb*255,0,255).astype('uint8')
    if fx["rain"]:
        rain(pic,seconds,projection,plane,shot)
    return pic

def rain(pic,seconds,projection,plane,shot):
    h,w=pic.shape[:2]
    rng=np.random.default_rng(730+shot)
    layer=np.zeros_like(pic)
    for k in range(3):
        count=(58 if shot<=7 else 110)//(k+1)
        u,v,s=rng.random((3,count))
        y=(v+seconds*(.87+.56*k+.27*s))%1
        x=(u-seconds*(.12+.055*k))%1
        length=(.009+.006*k)*h
        for a,b in zip(x*w,y*h):
            if shot<=7 and .11*w<a<.84*w:continue
            cv2.line(layer,(int(a),int(b)),(int(a-.23*length),int(b+length)),(64,52,38),1,cv2.LINE_AA)
    # World-space expanding rings projected onto the reflecting plane.
    x,z,phase=rng.random((3,155))
    x,z=8*x-4,11*z-5
    visible=(x<-1.7)|(x>1.63) if shot<=7 else np.ones_like(x,dtype=bool)
    pos=projection@np.stack([x,x*0+plane+.008,z,np.ones_like(x)])
    for j in np.flatnonzero(visible&(pos[3]>1.)):
        age=(phase[j]+seconds*1.66)%1
        a,b=pos[:2,j]/pos[3,j]
        if abs(a)>1 or not -.99<b<-.29:continue
        r=max(1,int(h*.059*age/pos[3,j]))
        c=int(120*(1-age))
        cv2.ellipse(layer,(int((1+a)*w*.5),int((1-b)*h*.5)),(r,max(1,r//4)),0,0,360,(c,c,c*.85),1,cv2.LINE_AA)
    cv2.addWeighted(pic,1.,layer,.65,0,dst=pic)
