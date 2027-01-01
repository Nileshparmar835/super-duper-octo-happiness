"""Render exported coaster sets with animated cameras, cast, props and directional shadows."""
import os,sys,json,gzip,base64,math,subprocess,time
from pathlib import Path
import surfaces,atmosphere,cinematic
from timeline import shots,starts,story
sys.path.append(str(Path(__file__).resolve().parents[2]))
from tools.camera_moves import select,move_camera
import moderngl as gl,numpy as np,cv2
from math import pi,sin,cos
cv2.setNumThreads(1)
ctx=gl.create_standalone_context(backend='egl') if sys.platform.startswith('linux') else gl.create_standalone_context()
W=int(os.getenv('WIDTH','360'));H=W*16//9
res=(W,H)
out=Path('out')
fbo=ctx.simple_framebuffer(res,dtype='f2')
reflection=ctx.texture(res,4,dtype='f2')
reflection.repeat_x=reflection.repeat_y=False
mirror=ctx.framebuffer(reflection,ctx.depth_renderbuffer(res))
maps=surfaces.maps(ctx)
shadow=ctx.depth_texture((1536,1536));shadow.compare_func='';shadow.repeat_x=False;shadow.repeat_y=False
sh=ctx.framebuffer(depth_attachment=shadow)
vert="""#version 330
in vec3 pos,nor; in vec2 uv; in mat4 model; in vec4 color; in float opacity;
uniform mat4 camera,action,sun;
out vec3 P,N;out vec4 C;out vec2 st;out vec3 lightP;out float alpha;
void main(){
 mat4 m=action*model;
 vec4 q=m*vec4(pos,1.);
 P=q.xyz;N=normalize(transpose(inverse(mat3(m)))*nor);C=color;alpha=opacity;
 st=vec2(uv.x,1.-uv.y);
 gl_Position=camera*q;lightP=(sun*q).xyz*.5+.5;
}"""
frag="""#version 330
in vec3 P,N;in vec4 C;in vec2 st;in vec3 lightP;in float alpha;
uniform vec3 eye,spot;uniform float night,t,shot;
uniform sampler2D tex,depth;uniform int mapped;
out vec4 pixel;
"""+atmosphere.declarations+"""
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
"""+atmosphere.brdf+"""
void main(){
 if(mirrorPass==1&&P.y<=planeY+.022) discard;
 vec4 a=mapped>0?texture(tex,st):vec4(1.);
 if(a.a<.44) discard;
 vec3 n=normalize(N),v=eye-P;
 float d=length(v);
 vec3 base=a.rgb*C.rgb;
 vec3 col=base;
 if(C.w<.5){
"""+atmosphere.material_code+"""
  float sunlit=1.;
  if(all(lessThan(abs(lightP-.5),vec3(.499)))){
    vec2 texel=1./vec2(textureSize(depth,0));
    float receiver=lightP.z-.0018;
    float blockers=0.,gap=0.;
    for(int j=0;j<8;j++){
      float angle=float(j)*2.39996;
      vec2 offset=vec2(cos(angle),sin(angle))*softness*1.5;
      float dz=receiver-textureLod(depth,lightP.xy+offset*texel,0.).r;
      if(dz>0.){gap+=dz;blockers+=1.;}
    }
    float radius=softness*clamp(.42+gap*48./max(1.,blockers),.42,2.2);
    sunlit=0.;
    for(int j=0;j<20;j++){
      float angle=float(j)*2.39996;
      vec2 offset=vec2(cos(angle),sin(angle))*sqrt((float(j)+.5)/20.)*radius;
      sunlit+=step(receiver,textureLod(depth,lightP.xy+offset*texel,0.).r)*.05;
    }
  }
  vec3 key=normalize(vec3(-.83,1.,.38));
  float diff=max(dot(n,key),0.);
  float spec=pow(max(0.,dot(n,normalize(normalize(v)+key))),34.);
  if(n.y>.75&&P.y<.03){
   float l=noise(P.xz*.54)*.27+noise(P.xz*3.)*.14+noise(P.xz*35.)*.18;
   base*=.71+l*.83;
   if(base.g>base.r)base=mix(base,vec3(.52,.37,.22),smoothstep(.47,.69,l));
  }
  if(P.y<.058 && P.y>-.05 && abs(n.y)>.7 && abs(P.x)<9. && shot>7.5 && shot<13.5){
    float road=smoothstep(1.3,.35,abs(P.x-.68*sin(P.z*.72))+.55*noise(P.xz*3.));
    base=mix(vec3(.12,.32,.35),vec3(.58,.36,.26),road);
    base*=.7+.4*noise(54.*P.xz)+.16*noise(P.xz*8.);
  }
  if(P.y<.045&&abs(n.y)>.7&&shot>17.5&&shot<30.5&&shot!=21.&&shot!=22.&&shot!=23.&&shot!=24.&&shot!=25.){
   float mud=1.-smoothstep(1.,2.8,abs(P.z)+noise(P.xz*.8)+.3*noise(P.xz*4.));
   base=mix(base,vec3(.69,.36,.21)*(.83+.31*noise(P.xz*18.)),mud);
  }
  vec3 day=base*(vec3(.47,.5,.59)+n.y*.09+vec3(.68,.624,.53)*diff*sunlit)+.32*spec*sunlit;
  vec3 moon=base*(vec3(.15,.21,.37)+vec3(.29,.32,.46)*diff*sunlit)+.34*spec;
  vec3 lamp=spot-P;
  float lam=max(.15,dot(n,normalize(lamp)))*2.15/(.65+dot(lamp,lamp));
  moon+=base*vec3(1.,.72,.46)*lam;
  if(shot>=5. && shot<=7.){
    float strip=exp(-abs(P.y-3.48)*2.);
    moon+=base*(vec3(.20,.13,.07)*strip+vec3(.14,.09,.047));
    if(abs(abs(P.x-.55)-.56)<.07 && abs(P.y-.655)<.015)
      moon+=vec3(.83,.84,.94)*pow(max(0.,cos(.9*P.z)),12.);
  }
  if(shot==0. && P.y>5.)day+=base*vec3(.37,.15,.06)*max(n.z,0.);
  col=mix(day,moon,night);
"""+atmosphere.surface_finish+"""
  float edge=abs(dot(n,normalize(v)));
  if(edge<.20)col*=.68;
 }
 float fog=1.-exp(-mix(.00025,.00021,night)*d*d);
 if(shot==31.&&C.w>.5&&P.z< -8.){
    float flame=noise(P.xy*2.-vec2(0.,t*3.))+.56*noise(P.xy*6.+t)+.22*noise(P.xy*17.);
    col=mix(vec3(1.,.56,.17),vec3(.23,.17,.22),smoothstep(2.5,6.1,P.y+flame-1.));
    col*=.5+.58*flame;
 }
 if(night>.5&&P.y<2.&&C.w<.5)col+=vec3(.10,.08,.145)*smoothstep(2.,14.,d)*noise(P.xz*.39-t);

 if(C.w>.5)fog*=.24;
 col=mix(col,mix(vec3(.65,.759,.862),vec3(.16,.22,.42),night),fog);
"""+atmosphere.lighting+"""
 // Hot iron and a warm work light reveal the bent rail during the second blow.
 if(shot==9.){
    float heat=exp(-.052*dot(P-spot,P-spot));
    float flash=exp(-pow(abs(fract(t*2.)-.38)*8.,2.));
    col+=vec3(1.,.47,.09)*heat*(.39+flash*.54);
 }
 if(shot==10.)col=mix(col,col*vec3(1.24,1.08,.79)+vec3(.042,.013,0.),.84);
 pixel=vec4(col,alpha);
}"""
prog=ctx.program(vertex_shader=vert,fragment_shader=frag)
prog['albedoR']=2;prog['normalM']=3;prog['reflected']=4;prog['viewport']=res
prog['skyLight']=5;prog['tex']=0;prog['depth']=1
sprog=ctx.program(vertex_shader="""#version 330
in vec3 pos;in mat4 model;uniform mat4 sun;void main(){gl_Position=sun*model*vec4(pos,1.);}""",fragment_shader='#version 330\nvoid main(){}')
def unit(v):return v/np.linalg.norm(v)
def mat(m):return np.ascontiguousarray(m.T,'f').tobytes()
def move(x=0,y=0,z=0):
    m=np.eye(4);m[:3,3]=[x,y,z];return m
def rot(a,i=0,j=1):
    m=np.eye(4);m[i,i]=m[j,j]=cos(a);m[i,j]=-sin(a);m[j,i]=sin(a);return m
def around(p,m):return move(*p)@m@move(*-np.array(p))
def ortho():
    z=unit(np.array([-.83,1,.38]));x=unit(np.cross([0,1,0],z));y=np.cross(z,x)
    m=np.eye(4);m[:3,:3]=[x/15,y/15,-z/40];return m@move(0,-3,2)
sun=ortho()
for p in prog,sprog:p['sun'].write(mat(sun))
def decode(s):
    return cv2.imdecode(np.frombuffer(base64.b64decode(s),np.uint8),-1)
def texture(im):
    a=ctx.texture((im.shape[1],im.shape[0]),4,cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA).tobytes())
    a.build_mipmaps();a.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);return a
def clouds(sky,night,i):
    rng=np.random.default_rng(41)
    y,x=np.mgrid[:H,:W].astype('f');y/=H;x/=W
    val=np.zeros((H,W),'f')
    for size,amp in [(4,1),(8,.54),(16,.29),(32,.17),(64,.09),(128,.06)]:
        val+=cv2.resize(rng.random((size*4,size),dtype='f'),res,interpolation=cv2.INTER_CUBIC)*amp
    if night:
        a=np.clip((val-1.27)*2.5,0,1)
        edge=np.clip((val-1.25)*6,0,1)-np.clip((val-1.38)*7,0,1)
        sky=sky.astype('f')+a[:,:,None]*[13,10,8]+edge[:,:,None]*[32,19,19]
    else:
        mask=np.zeros_like(val)
        for cx,cy,r in [(.13,.23,.09),(.82,.19,.135),(.54,.31,.048)]:
            dist=((x-cx)/r)**2+((y-cy)/(.29*r))**2
            mask=np.maximum(mask,np.clip((1.02-dist+(val-1.)*1.3)*9.,0,1)*(y<cy+.095*r))
        if i in (0,1,2,3,12,18,19,20,22,30):mask*=0
        sky=sky*.90+np.array([1,0,3])+val[:,:,None]*4.5
        sky=sky*(1-mask[:,:,None])+(226+val*15)[:,:,None]*mask[:,:,None]
        sun=np.exp(-((x-.96)**2+(y-.24)**2*2.)*5)[:,:,None]
        if i in [18,19,20,22,28,29,30,31]:sky=sky*(1-.76*sun)+250*.76*sun
    return np.clip(sky,0,255).astype('uint8')
def sparks(img,u,i):
    rng=np.random.default_rng(22)
    x,y=int(W*.58),int(H*(.735 if i==8 else .67))
    for a,r in zip(rng.uniform(-3.1,0,44),rng.uniform(.25,1.27,44)):
        def loc(v):return (int(x+W*v*r*cos(a)),int(y+W*(v*r*sin(a)+v*v)))
        cv2.line(img,loc(u*.8),loc(u),(72,188,255),max(1,W//300),cv2.LINE_AA)
    cv2.circle(img,(x,y),max(1,int(W*.08*(1-u/.42))),(175,245,255),-1)
def technical_camera(path, t, duration=1, mode="exact", side=1):
    # Use a fixed world up and independent eye/target tracks for optical demonstrations.
    def track(name):
        a=np.array(path[name],float)
        b=np.array(path.get(name+'End',a),float)
        return a+(b-a)*t
    eye,target,fov=move_camera(track('eye'),track('target'),path['fov'],t,duration,mode,side)
    def unit(v):
        n=np.linalg.norm(v)
        if n<1e-7:raise ValueError("Degenerate camera path")
        return v/n
    z=unit(eye-target)
    x=unit(np.cross([0.,1.,0.],z))
    m=np.eye(4)
    m[:3,:3]=np.column_stack([x,np.cross(z,x),z])
    m[:3,3]=eye
    return m,fov

def drawset(i):
    with gzip.open(out/f'{i}.gz') as f:data=json.load(f)
    path=data.get('technical')
    if path:
        i=-1  # Disable all park-specific effects, props, weather and character overrides.
    surfaces.dress(data['groups'],i)
    cam=np.array(data['cam']).reshape(4,4).T
    fx=cinematic.settings(story,path['scene'] if path else i,data['night'],bool(path))
    night=int(fx['night'])
    prog['night']=float(night)
    prog['spot']=(-.51,2.84,.33) if i in [5,6,7] else (0.,1.34,.37)
    tex={k:texture(decode(v)) for k,v in data['images'].items() if k!=data['sky']}
    sky=cv2.resize(decode(data['images'][data['sky']])[:,:,:3],res)
    if not path:sky=clouds(sky,night,i)
    groups=[];resources=list(tex.values())
    sh.use();sh.clear();ctx.enable(gl.DEPTH_TEST)
    for g in data['groups']:
        verts=np.column_stack([np.reshape(g[k],(-1,n)) for k,n in [('p',3),('n',3),('u',2)]]).astype('f')
        ins=np.asarray(g['items'],'f')
        vb=ctx.buffer(verts);ib=ctx.buffer(ins)
        idx=ctx.buffer(np.array(g['idx'],'i')) if g['idx'] else None
        vao=ctx.vertex_array(prog,[(vb,'3f 3f 2f','pos','nor','uv'),(ib,'16f 4f f /i','model','color','opacity')],idx)
        resources.extend([vb,ib,vao])
        if idx:resources.append(idx)
        if not g.get('cast') and not g.get('motion') and ins[0,20]==1:
            sva=ctx.vertex_array(sprog,[(vb,'3f 20x','pos'),(ib,'16f 20x /i','model')],idx)
            sva.render(instances=len(ins));sva.release()
        groups.append((vao,ins,g))
    groups.sort(key=lambda item:item[1][0,20]<1)
    shadow.use(1)
    for channel,texture_map in enumerate(maps,2):texture_map.use(channel)
    plane=fx['plane']
    env=cinematic.environment(ctx,night,fx['hdri'])
    resources.append(env)
    env.use(5)
    for key in ('softness','environment','reflection','volume'):
        prog[key]=float(fx[key])
    if fx['particles']:
        particles,handles=cinematic.dust(ctx,fx['particles'],cam[:3,3]-cam[:3,2]*6,night,W)
        resources.extend(handles)
    prog['planeY']=plane
    index=next(j for j,item in enumerate(shots) if item['scene']==(path['scene'] if path else i))
    duration=starts[index+1]-starts[index]
    ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
    def frame(u):
        prog['t']=u;prog['shot']=float(i)
        q=u-.5;a=2*pi*u
        lens=data['fov']
        if path:
            travel=min(1.,u*(duration+8/30)/duration)
            mode=select(shots[index],index,story.get('explainer',False))
            flight,lens=technical_camera(path,travel,duration,mode,1 if index%2 else -1)
        else:
            sign=1 if i%2==0 else -1
            flight=cam.copy()
            distance={0:6.7,1:12,2:5.9,3:1.88,4:7.35,5:6.6,6:6.35,7:3.6,8:5.9,9:8.8,10:3.61,11:5.8,12:20,13:8.3,14:6.3,15:8.5,16:7,17:5.8,18:17,19:19,20:18,21:9.45,22:4.8,23:28,24:16,25:6.6,26:7.9,27:6.3,28:5.7,29:6.5,30:27,31:4.57}[i]
            pan=(.32*q-.038*sin(a))*sign
            if i in (0,3,5,6,7,10,11,14,16,17,28,31):pan*=.58
            if i in (18,19,20,23,24,26,27,29):pan*=1.88
            shift={4:.012,11:-.01,16:.038,28:.035,29:-.082}.get(i,0.)
            push=.31*q*sign
            # Follow the test car as it arrives and close in on the second aerial.
            if i==6:push+=.16-.09*q
            if i==10:push+=.17-.12*q
            if i in (3,4,11,16,21,22,28,29):push=push*.55-.11
            if i in (18,19,20):push=.32*q
            # Orbit the point of interest and dolly toward it with slight roll.
            flight=flight@move(shift*distance,0,-distance)@rot(pan,0,2)@rot(.049*sin(a+.4),1,2)@move(0,0,distance*(1-push))@rot(.045*sin(a*.84))
        k=1/math.tan(math.radians(lens)*.5)
        proj=np.array([[k*H/W,0,0,0],[0,k,0,0],[0,0,-1.0006,-.07],[0,0,-1,0]])
        seconds=starts[index]+u*(duration+8/30)
        prog['clockTime']=seconds
        projection=proj@np.linalg.inv(flight)
        calls=[]
        for j,(vao,ins,g) in enumerate(groups):
            m=np.eye(4);pose=0
            if 'cast' in g:
                b=ins[0,12:15];h=np.linalg.norm(ins[0,4:7]);p=a+j*1.355
                pose=1 if .65<(u*1.37+j*.225)%1<.70 else (2 if sin(p*1.25)>.69 else 0)
                if .35<u<.62:pose=0
                if i in (8,9,11,14,15,16) and cos(p)>.38 and not .35<u<.62:pose=3
                if i==11 and b[0]<0:m=move(.34,0,0)
                if i in (14,15,16):m=move(.041*sin(p),.029*abs(sin(2*p)),.24*q)
                m=m@around(b-[0,h*.42,0],rot(.039*sin(p*1.31)))
            if 'motion' in g:
                name=g['motion']['name'];b=g['motion']['pivot']
                if path and name.startswith('gait:'):
                    track=g['motion']
                    frac=(travel-track['start'])/(track['end']-track['start'])
                    shift=np.asarray(track['delta'],float)*min(1,max(0,frac))
                    if 'cast' in g and 0<frac<1:
                        run=track['gait']=='run'
                        cycles=max(1,round(np.linalg.norm(track['delta'])/(1.24 if run else .9)))
                        phase=frac*cycles
                        pose=4+int(phase*4)%4
                        shift[1]+=abs(sin(2*pi*phase))*h*(.048 if run else .021)
                    m=move(*shift)@m
                if path and name.startswith('spin:'):
                    m=around(b,rot((seconds-g['motion'].get('origin',0))*float(g['motion']['rate']),*g['motion'].get('axes',[0,1])))
                if path and name.startswith('slide:'):
                    m=move(*(np.array(g['motion']['delta'])*travel))
                if name=='nose':m=flight@np.linalg.inv(cam)
                if name=='test':
                    # Walk the approach by arc length and align with its tangent.
                    offset=-7+6.6*u if i==5 else -.4+.78*(1-math.exp(-6*u))
                    turn=max(0.,-1.65-offset)/4.7
                    m=move(4.7*(1-cos(turn)),0,max(offset,-1.65)-4.7*sin(turn))@around(b,rot(turn,0,2))
                if name=='hook':m=around(b,rot(-1.46*q))@around([-.36,5.82,-1],rot(1.57))
                if name=='float':m=around(b,rot(.79*q))@move(-2.3*q,-1.28*q*q,0)
                if name=='hammer':m=around(b,rot(-1.26+1.41*cos(2*a)))
                if name=='ride':
                    angle={18:0,19:.06,20:.12,26:1.43*u,27:1.43+1.64*u,29:3.15+2.95*u,30:6.28}.get(i,0)
                    m=move(1.78*sin(angle),3.94*(1-cos(angle)),0)@around([0,1.24,0],rot(math.atan2(3.94*sin(angle),1.78*cos(angle))))
                if name=='circle':m=around([0,4,0],rot((.93 if i==25 else 5.7)*q))
                if name=='car':m=around(b,rot(q*(.6 if i==21 else 1.03),2,0))@around([0,.46,0],rot(0 if i==21 else max(0,u-.51)*5.6,1,2))@move(0,0 if i==21 else max(0,u-.48)*1.6,0)
                if name=='burst':
                    s=min(1,.07+u*2.45);m=around(b,np.diag([s,s,s,1]))@move(0,u*.94,0)
            if i==12 and not g.get('cast') and not g.get('frames') and np.max(ins[:,13])>5:
                m=np.diag([1+.38*max(0,1-u*1.7),1-.19*max(0,1-u*1.7),1,1])@m
            calls.append((vao,len(ins),mat(m),g['frames'][pose] if g['frames'] else None))
        for reflected in ([True,False] if fx['reflection']>0 else [False]):
            prog['mirrorPass']=int(reflected)
            if reflected:
                # Reflect the full camera basis, then clip below the waterline.
                flip=move(0,2*plane,0)@np.diag([1,-1,1,1])
                mirror.use();mirror.clear(.055,.11,.215,1.)
                shadow.use(4)
                prog['camera'].write(mat(projection@flip))
                prog['eye']=tuple((flip@flight)[:3,3])
            else:
                fbo.use();fbo.clear(0,0,0,0)
                reflection.use(4)
                prog['camera'].write(mat(projection))
                prog['eye']=tuple(flight[:3,3])
            for vao,count,action,tag in calls:
                prog['action'].write(action);prog['mapped']=int(tag is not None)
                if tag:tex[tag].use(0)
                vao.render(instances=count)
        if fx['particles']:
            particles(fbo,mat(projection),seconds)
        raw=np.frombuffer(fbo.read(components=4,dtype='f4'),np.float32).reshape(H,W,4)[::-1]
        img=atmosphere.finish(raw,np.roll(sky,int((u-.5)*W*.048),axis=1),i,seconds,projection,plane,fx,night)
        if i==8 or i==9:
            pulse=(u*2)%1
            if .34<pulse<.76:
                sparks(img,pulse-.34,i)
        return img
    return frame,resources
if __name__=='__main__':
    for i in (list(map(int,sys.argv[1:])) or range(32)):
        t=time.time();draw,resources=drawset(i)
        cv2.imwrite(str(out/f's{i:02}.jpg'),draw(.5))
        for r in resources:r.release()
        print(i,time.time()-t,flush=True)
