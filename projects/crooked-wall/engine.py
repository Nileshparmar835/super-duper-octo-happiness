"""Small forward PBR renderer (moderngl/EGL) for the auction world."""
import numpy as np, moderngl as gl, cv2
from math import sin, cos, pi, tan, radians

cv2.setNumThreads(1)

# ---------------------------------------------------------------- matrices
def T(x=0, y=0, z=0):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m
def R(axis, a):
    m = np.eye(4); c, s = cos(a), sin(a)
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
    m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def S(x, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return np.diag([x, y, z, 1.0])
def unit(v):
    v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def rgb(h):
    return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255]) / 255.0

# material = (roughness, metal, emissive, pattern)
MATTE = (.8, 0, 0, 0); SATIN = (.45, 0, 0, 0); GLOSS = (.18, 0, 0, 0)
GOLD = (.26, 1, 0, 6); BRASS = (.34, 1, 0, 0); MARBLE = (.14, 0, 0, 1)
WOOD = (.38, 0, 0, 2); CARD = (.92, 0, 0, 3); VELVET = (.95, 0, 0, 4)
CARPET = (1.0, 0, 0, 5); WALL = (.85, 0, 0, 7); PAPER = (.9, 0, 0, 8)
STONE = (.25, 0, 0, 9)
def glow(k): return (1, 0, k, 0)


class Mesh:
    """Accumulates triangles: pos3 nor3 col3 mat4 uv2."""
    def __init__(self): self.parts = []
    def add(self, pos, nor, col, mat, uv=None):
        pos = np.asarray(pos, 'f4').reshape(-1, 3)
        n = len(pos)
        a = np.zeros((n, 15), 'f4')
        a[:, :3] = pos; a[:, 3:6] = np.asarray(nor, 'f4').reshape(-1, 3)
        a[:, 6:9] = rgb(col) if isinstance(col, int) else col
        a[:, 9:13] = mat
        if uv is not None: a[:, 13:15] = np.asarray(uv, 'f4').reshape(-1, 2)
        self.parts.append(a); return self
    def data(self):
        return np.concatenate(self.parts) if self.parts else np.zeros((0, 15), 'f4')
    def _xf(self, m, pos, nor, col, mat):
        p = pos @ m[:3, :3].T + m[:3, 3]
        nm = np.linalg.inv(m[:3, :3]).T
        n = nor @ nm.T
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        self.add(p, n, col, mat)

    def box(self, c, s, col, mat=MATTE, rot=None, bevel=None):
        """Bevelled box: bevel edges catch the light like real trim."""
        hx, hy, hz = [v / 2 for v in s]
        b = min(.018, min(hx, hy, hz) * .35) if bevel is None else min(bevel, min(hx, hy, hz) * .9)
        h = np.array([hx, hy, hz])
        pos = []; nor = []
        def tri(a, bb, c_, n):
            if np.dot(np.cross(bb - a, c_ - a), n) < 0: bb, c_ = c_, bb
            pos.extend([a, bb, c_]); nor.extend([n] * 3)
        def quad(a, bb, c_, d, n): tri(a, bb, c_, n); tri(a, c_, d, n)
        def V(sign, k):  # vertex of the face normal to axis k
            v = sign * (h - b); v[k] = sign[k] * h[k]; return v
        signs = lambda *a: np.array(a, float)
        for k in range(3):
            i, j = [a for a in range(3) if a != k]
            for sk in (-1, 1):
                q = []
                for si, sj in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    s_ = np.zeros(3); s_[k] = sk; s_[i] = si; s_[j] = sj; q.append(V(s_, k))
                n = np.zeros(3); n[k] = sk; quad(*q, n)
        if b > 1e-4:
            for k in range(3):  # edges parallel to axis k
                i, j = [a for a in range(3) if a != k]
                for si in (-1, 1):
                    for sj in (-1, 1):
                        a = np.zeros(3); a[i] = si; a[j] = sj; a[k] = -1
                        bb = a.copy(); bb[k] = 1
                        n = np.zeros(3); n[i] = si; n[j] = sj
                        quad(V(a, i), V(bb, i), V(bb, j), V(a, j), unit(n))
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        s_ = signs(sx, sy, sz)
                        tri(V(s_, 0), V(s_, 1), V(s_, 2), unit(s_))
        m = T(*c) @ (rot if rot is not None else np.eye(4))
        self._xf(m, np.array(pos), np.array(nor), col, mat); return self

    def lathe(self, c, profile, col, mat=MATTE, seg=20, flute=0, rot=None):
        """profile = [(radius, y), ...] revolved around y."""
        pos = []; nor = []
        ang = np.linspace(0, 2 * pi, seg + 1)
        rad = 1 - flute * (np.arange(seg + 1) % 2)
        for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
            d = unit((y1 - y0, r0 - r1))
            for i in range(seg):
                p = []; n = []
                for r, y, k in ((r0, y0, i), (r1, y1, i), (r1, y1, i + 1), (r0, y0, i + 1)):
                    a = ang[k]; rr = r * rad[k]
                    p.append((rr * cos(a), y, rr * sin(a)))
                    n.append((d[0] * cos(a), d[1], d[0] * sin(a)))
                for t in (0, 1, 2, 0, 2, 3): pos.append(p[t]); nor.append(n[t])
        m = T(*c) @ (rot if rot is not None else np.eye(4))
        self._xf(m, np.array(pos), np.array(nor), col, mat); return self
    def cyl(self, c, r, h, col, mat=MATTE, seg=16, r2=None, rot=None):
        r2 = r if r2 is None else r2
        return self.lathe(c, [(0, 0), (r, 0), (r2, h), (0, h)], col, mat, seg, rot=rot)
    def ball(self, c, r, col, mat=MATTE, seg=10, scale=(1, 1, 1)):
        prof = [(r * sin(a), -r * cos(a)) for a in np.linspace(0, pi, seg // 2 + 3)]
        m = Mesh().lathe((0, 0, 0), prof, col, mat, seg)
        d = m.data()
        self._xf(T(*c) @ S(*scale), d[:, :3], d[:, 3:6], col, mat); return self
    def beam(self, a, b, r, col, mat=MATTE, seg=8):
        a = np.array(a, float); b = np.array(b, float); d = b - a; L = np.linalg.norm(d)
        y = d / L; x = unit(np.cross(y, (0, 0, 1) if abs(y[2]) < .9 else (1, 0, 0))); z = np.cross(x, y)
        m = np.eye(4); m[:3, 0] = x; m[:3, 1] = y; m[:3, 2] = z
        return self.cyl(tuple(a), r, L, col, mat, seg, rot=m)
    def ring(self, c, R_, r, col, mat=GOLD, seg=40, rot=None, arc=(0, 2 * pi)):
        pos = []; nor = []
        for i in range(seg):
            a0 = arc[0] + (arc[1] - arc[0]) * i / seg; a1 = arc[0] + (arc[1] - arc[0]) * (i + 1) / seg
            for j in range(8):
                q = []; n = []
                for a, k in ((a0, j), (a1, j), (a1, j + 1), (a0, j + 1)):
                    t = k * pi / 4
                    q.append(((R_ + r * cos(t)) * cos(a), (R_ + r * cos(t)) * sin(a), r * sin(t)))
                    n.append((cos(t) * cos(a), cos(t) * sin(a), sin(t)))
                for t in (0, 1, 2, 0, 2, 3): pos.append(q[t]); nor.append(n[t])
        m = T(*c) @ (rot if rot is not None else np.eye(4))
        self._xf(m, np.array(pos), np.array(nor), col, mat); return self


def quad_data(corners, col=(1, 1, 1), mat=MATTE, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """corners: top-left, top-right, bottom-right, bottom-left (image order)."""
    p = [np.array(v, float) for v in corners]
    n = unit(np.cross(p[3] - p[0], p[1] - p[0]))
    idx = (0, 3, 2, 0, 2, 1)
    return Mesh().add([p[i] for i in idx], [n] * 6, col, mat, [uv[i] for i in idx]).data()


VERT = """#version 330
in vec3 pos,nor,col; in vec4 mat; in vec2 uv;
uniform mat4 camera,model,sun;
out vec3 P,N,C,O,ON; out vec4 M; out vec2 st; out vec3 LP;
void main(){
  vec4 w=model*vec4(pos,1.);
  P=w.xyz; O=pos; ON=nor; N=mat3(model)*nor; C=col; M=mat; st=uv;
  gl_Position=camera*w; LP=(sun*w).xyz*.5+.5;
}"""

FRAG = """#version 330
in vec3 P,N,C,O,ON; in vec4 M; in vec2 st; in vec3 LP;
uniform vec3 eye,sunDir,sunCol,skyCol,gndCol,fogCol;
uniform float fogK,time,clipY,alphaMul,reflectOn,level;
uniform vec3 skyTop,skyHor,sunSky;
uniform int mode;           // 0 plain, 1 lit texture, 2 screen, 3 cast card, 4 volumetric
uniform sampler2D tex; uniform sampler2D shadowMap; uniform sampler2D mirrorMap;
uniform vec2 viewport;
uniform int nL;
uniform vec3 lPos[10],lCol[10],lDir[10]; uniform float lCos[10];
layout(location=0) out vec4 outColor;
layout(location=1) out vec4 outMask;
float hash(vec3 p){p=fract(p*.3183099+vec3(.1,.2,.3));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
  return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return noise(p)*.55+noise(p*2.1)*.28+noise(p*4.3)*.17;}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
vec3 env(vec3 r){
  vec3 c=mix(lin(vec3(.16,.09,.07)),lin(vec3(.55,.48,.50)),smoothstep(-.3,.5,r.y));
  c+=vec3(1.6,1.25,.8)*pow(max(0.,dot(r,normalize(vec3(-.5,.7,.5)))),18.);
  c+=vec3(.9,.8,.9)*pow(max(0.,dot(r,normalize(vec3(.8,.35,.4)))),30.);
  c+=vec3(1.,.7,.35)*.6*smoothstep(.55,1.,noise(r*5.));
  return c;
}
void main(){
  if(P.y<clipY) discard;
  outMask=vec4(0.);
  float dist=length(eye-P);
  if(mode==3){
    vec4 t=texture(tex,st);
    if(t.a<.45) discard;
    outColor=vec4(t.rgb*C,dist); outMask=vec4(1.,0,0,1); return;
  }
  vec3 V=normalize(eye-P);
  if(mode==0 && int(M.w+.5)==11){
    vec3 d=-V; float h=clamp(d.y,0.,1.);
    vec3 c=mix(lin(skyHor),lin(skyTop),pow(h,.55));
    float cl=smoothstep(.52,.78,fbm(vec3(d.x*4.+time*.02,d.y*11.,d.z*4.)));
    c=mix(c,mix(lin(skyHor),vec3(1.),.6),cl*.75*smoothstep(0.,.12,h)*C.r);
    float s=max(0.,dot(d,normalize(sunSky)));
    c+=vec3(1.2,.85,.45)*(pow(s,700.)*3.+pow(s,12.)*.18)*C.r;
    c+=vec3(1.)*step(.985,noise(d*160.))*(1.-C.r)*smoothstep(.05,.3,h);
    outColor=vec4(c,70.); return;
  }
  if(mode==0 && int(M.w+.5)==10){
    float isl=-.9+2.0*exp(-dot(P.xz,P.xz)/7.84);
    float bx=P.x-.6*sin(P.z*.4);
    float bar=(P.z<0.&&P.z>-15.)? .07-bx*bx/3.6 : -9.;
    float flat_=(P.z<=-12.5&&P.z>-21.&&abs(P.x)<6.)? .05 : -9.;
    float depth=level-max(max(isl,bar),flat_);
    vec2 q=P.xz;
    float e=.08;
    #define WV(p) (noise(vec3((p)*1.5+vec2(time*.5,time*.3),time*.25))*.6+noise(vec3((p)*4.+vec2(-time*.7,time*.5),0.))*.25)
    float w0=WV(q);
    vec3 n=normalize(vec3((w0-WV(q+vec2(e,0.)))*1.3,1.,(w0-WV(q+vec2(0.,e)))*1.3));
    vec3 base=mix(lin(vec3(.30,.83,.76)),lin(vec3(.02,.30,.52)),smoothstep(0.,1.1,depth));
    float fr=.04+.6*pow(1.-clamp(dot(n,V),0.,1.),4.);
    vec3 r=reflect(-V,n);
    vec3 sky=mix(lin(skyHor),lin(skyTop),clamp(r.y*1.6,0.,1.));
    vec3 col=base*(skyCol+sunCol*.45)*(.9+.3*w0)*(1.-fr)+sky*fr;
    col+=sunCol*pow(max(0.,dot(r,normalize(sunSky))),120.)*1.4;
    float foam=smoothstep(.16,0.,depth+.06*sin(time*2.+q.x*3.+q.y*2.))*step(-.2,depth);
    foam*=smoothstep(.25,.6,noise(vec3(q*7.,time)));
    col=mix(col,vec3(.9,.95,.95),clamp(foam,0.,1.));
    float fog=1.-exp(-fogK*fogK*dist*dist);
    outColor=vec4(mix(col,fogCol,fog),dist); return;
  }
  if(mode==4){
    vec3 n=normalize(N);
    float a=pow(abs(dot(n,V)),2.2)*alphaMul*(.55+.45*noise(P*2.6+vec3(0,-time*.25,0)))*smoothstep(0.,1.,st.y*.85+.15);
    outColor=vec4(C*a,a*dist); outMask=vec4(0.); return;
  }
  vec3 n=normalize(N); if(!gl_FrontFacing) n=-n;
  vec3 base=C; float rough=M.x,metal=M.y,emis=M.z; int pat=int(M.w+.5);
  if(mode==1||mode==2){
    vec4 t=texture(tex,st); if(t.a<.3) discard;
    base=t.rgb*C;
    if(mode==2){ outColor=vec4(lin(base)*(1.+emis),dist); return; }
    if(!gl_FrontFacing) base=vec3(.78,.66,.46)*(.9+.2*fbm(P*60.));
  }
  float refl=0.;
  if(pat==1){ // polished marble tiles with diamond inlay
    vec2 g=P.xz/1.3; vec2 c=floor(g); vec2 f=fract(g);
    float chk=mod(c.x+c.y,2.);
    float w=fbm(P*1.3); float vein=pow(1.-abs(sin((P.x*1.7+P.z*.9)+w*7.)),14.);
    base=mix(vec3(.93,.89,.81),vec3(.16,.27,.30),chk);
    base*=.9+.18*fbm(P*3.);
    base=mix(base,mix(vec3(.55,.45,.38),vec3(.75,.80,.76),chk),vein*.7);
    float dia=abs(f.x-.5)+abs(f.y-.5);
    if(min(min(f.x,1.-f.x),min(f.y,1.-f.y))<.012) {base=vec3(.83,.63,.26);metal=1.;rough=.3;}
    if(chk<.5 && abs(dia-.2)<.014){base=vec3(.83,.63,.26);metal=1.;rough=.3;}
    refl=1.;
  } else if(pat==2){ // wood grain
    float g=fbm(vec3(O.x*14.,O.y*1.3,O.z*14.));
    float ring=fract(g*5.+noise(O*2.)*2.);
    base*=.74+.34*smoothstep(.15,.75,ring)+.12*noise(vec3(O.x*90.,O.y*7.,O.z*90.));
  } else if(pat==3){ // corrugated cardboard
    float fib=noise(O*vec3(210.,55.,210.)); float blot=fbm(O*7.);
    base*=.86+.14*fib+.18*blot;
    base*=1.-.07*smoothstep(.6,1.,sin(O.x*190.+ON.z*.5));
    base=mix(base,base*.66,smoothstep(.66,.8,fbm(O*3.3+9.)));
    base*=1.-.25*smoothstep(.985,1.,1.-abs(noise(O*vec3(3.,26.,3.))-.5));
  } else if(pat==4){ // velvet
    base*=.85+.3*noise(P*90.);
    base+=base*pow(max(0.,1.-abs(dot(n,V))),2.5)*1.6;
  } else if(pat==5){ // carpet
    base*=.8+.36*noise(P*70.)+.1*noise(P*12.);
  } else if(pat==6){ // worked gold
    base*=.86+.28*noise(P*18.);
  } else if(pat==7){ // damask wall
    vec2 q=vec2(P.x+P.z,P.y)*2.2; vec2 f=fract(q+vec2(0,.5*mod(floor(q.x),2.)))-.5;
    float m=smoothstep(.36,.32,length(f*vec2(1.3,.9))+.07*cos(atan(f.y,f.x)*6.));
    base*=(1.+.16*m)*(.93+.14*noise(P*40.));
  } else if(pat==8){ base*=.9+.2*fbm(O*25.); }
  else if(pat==9){ float w=fbm(O*4.); float vein=pow(1.-abs(sin(O.y*7.+O.x*3.+w*8.)),12.); base=mix(base*(.9+.2*w),base*.5,vein); }
  vec3 alb=lin(base);
  vec3 F0=mix(vec3(.04),alb,metal);
  vec3 diffC=alb*(1.-metal);
  float shin=exp2(10.*(1.-rough)+1.);
  float ndv=clamp(dot(n,V),0.,1.);
  vec3 F=F0+(1.-F0)*pow(1.-ndv,5.)*(1.-rough);
  // ambient with a soft floor/wall occlusion term
  float hemi=n.y*.5+.5;
  float ao=mix(.62,1.,smoothstep(0.,.55,P.y))*(1.-.0);
  if(abs(n.y)>.9&&P.y<.02) ao=1.;
  vec3 col=diffC*mix(gndCol,skyCol,hemi)*ao;
  col+=env(reflect(-V,n))*F*(1.-rough*.7)*(metal>.5?1.1:.45)*ao;
  if(metal>.5) col+=alb*mix(gndCol,skyCol,hemi)*.55;
  // shadowed key light
  float lit=1.;
  if(all(lessThan(abs(LP-.5),vec3(.499)))){
    lit=0.; float ts=1./1536.;
    for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++) lit+=step(LP.z-.0022,texture(shadowMap,LP.xy+vec2(i,j)*ts*1.3).r)/9.;
  }
  float nl=max(dot(n,sunDir),0.);
  vec3 H=normalize(sunDir+V);
  col+=sunCol*nl*lit*(diffC+F0*pow(max(dot(n,H),0.),shin)*(shin+8.)/25.);
  for(int i=0;i<nL;i++){
    vec3 d=lPos[i]-P; float r2=dot(d,d); vec3 L=d*inversesqrt(r2);
    float cone=lCos[i]<-.99?1.:smoothstep(lCos[i],lCos[i]+.09,dot(-L,lDir[i]));
    float att=cone/(1.+r2*.22);
    float k=max(dot(n,L),0.);
    vec3 h=normalize(L+V);
    col+=lCol[i]*att*k*(diffC+F0*pow(max(dot(n,h),0.),shin)*(shin+8.)/30.);
  }
  col+=alb*emis;
  if(pat==8) col+=sunCol*lit*step(.86,noise(floor(P*26.)+.5))*step(.9,hash(floor(P*26.+floor(dot(V,vec3(7.))))))*.9;
  if(refl>.5&&reflectOn>.5&&n.y>.9){
    vec2 s=gl_FragCoord.xy/viewport;
    vec2 wob=(vec2(noise(P*5.),noise(P*5.+7.))-.5)*.008;
    vec3 m=vec3(0.);
    for(int i=0;i<5;i++){ vec2 o=vec2(float(i-2)*.0022,float((i*3)%5-2)*.0026); m+=texture(mirrorMap,s+wob+o).rgb; }
    m/=5.;
    float fr=.16+.6*pow(1.-ndv,3.);
    col=col*(1.-fr*.5)+m*fr;
  }
  float fog=1.-exp(-fogK*fogK*dist*dist);
  col=mix(col,fogCol,fog);
  outColor=vec4(col,dist);
}"""


class Renderer:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.ctx = ctx = gl.create_standalone_context(backend='egl')
        self.prog = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.sprog = ctx.program(vertex_shader="#version 330\nin vec3 pos; uniform mat4 sun,model; void main(){gl_Position=sun*model*vec4(pos,1.);}",
                                 fragment_shader="#version 330\nvoid main(){}")
        self.color = ctx.texture((W, H), 4, dtype='f4'); self.mask = ctx.texture((W, H), 4)
        self.fbo = ctx.framebuffer([self.color, self.mask], ctx.depth_renderbuffer((W, H)))
        mw, mh = W // 3, H // 3
        self.mcolor = ctx.texture((mw, mh), 4, dtype='f4'); self.mmask = ctx.texture((mw, mh), 4)
        self.mcolor.repeat_x = self.mcolor.repeat_y = False
        self.mfbo = ctx.framebuffer([self.mcolor, self.mmask], ctx.depth_renderbuffer((mw, mh)))
        self.shadow = ctx.depth_texture((1536, 1536)); self.shadow.compare_func = ''
        self.shadow.repeat_x = self.shadow.repeat_y = False
        self.sfbo = ctx.framebuffer(depth_attachment=self.shadow)
        self.meshes = {}; self.textures = {}
        self.prog['tex'] = 0; self.prog['shadowMap'] = 1; self.prog['mirrorMap'] = 2

    def _vao(self, data):
        vb = self.ctx.buffer(np.ascontiguousarray(data, 'f4').tobytes())
        vao = self.ctx.vertex_array(self.prog, [(vb, '3f 3f 3f 4f 2f', 'pos', 'nor', 'col', 'mat', 'uv')])
        sv = self.ctx.vertex_array(self.sprog, [(vb, '3f 48x', 'pos')])
        return vao, sv, vb

    def mesh(self, name, data):
        self.meshes[name] = self._vao(data)

    def texture(self, name, rgba):
        if name not in self.textures:
            a = np.ascontiguousarray(rgba)
            t = self.ctx.texture((a.shape[1], a.shape[0]), 4, a.tobytes())
            t.build_mipmaps(); t.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR); t.anisotropy = 4.0
            t.repeat_x = t.repeat_y = False
            self.textures[name] = t
        return name

    def render(self, sc):
        """sc: dict(env, eye, target, fov, roll, static, dyn[(name,model)], quads[(data,tex,mode)], cones[data,alpha], cast[(data,tex,tint)], time)"""
        ctx = self.ctx; p = self.prog; W, H = self.W, self.H; e = sc['env']
        eye = np.array(sc['eye'], float)
        z = unit(eye - sc['target']); x = unit(np.cross((0, 1, 0), z)); y = np.cross(z, x)
        r = sc.get('roll', 0.0)
        x, y = x * cos(r) + y * sin(r), y * cos(r) - x * sin(r)
        view = np.eye(4); view[0, :3] = x; view[1, :3] = y; view[2, :3] = z; view[:3, 3] = -view[:3, :3] @ eye
        f = 1 / tan(radians(sc['fov']) / 2); n, fa = .05, 80.
        proj = np.array([[f * H / W, 0, 0, 0], [0, f, 0, 0], [0, 0, (fa + n) / (n - fa), 2 * fa * n / (n - fa)], [0, 0, -1, 0]])
        vp = proj @ view
        mat = lambda m: np.ascontiguousarray(m.T, 'f4').tobytes()
        sd = unit(e['sunDir']); sx = unit(np.cross((0, 1, 0), sd)); sy = np.cross(sd, sx)
        c = np.array(e['center'], float); half = e.get('half', 7.0)
        sun = np.eye(4); sun[0, :3] = sx / half; sun[1, :3] = sy / half; sun[2, :3] = -sd / 25; sun[:3, 3] = -sun[:3, :3] @ c
        p['sun'].write(mat(sun)); self.sprog['sun'].write(mat(sun))
        dyn = [(e['static'], np.eye(4))] + sc.get('dyn', [])
        ctx.enable(gl.DEPTH_TEST); ctx.disable(gl.BLEND | gl.CULL_FACE)
        self.sfbo.use(); ctx.viewport = (0, 0, 1536, 1536); self.sfbo.clear(depth=1.0)
        for name, m in dyn:
            if name.startswith('sky') or name == 'water': continue
            self.sprog['model'].write(mat(m)); self.meshes[name][1].render()
        for name, val in (('sunDir', tuple(sd)), ('sunCol', e['sunCol']), ('skyCol', e['sky']), ('gndCol', e['gnd']),
                          ('fogCol', e['fog']), ('fogK', e['fogK']), ('time', sc.get('time', 0.)), ('level', sc.get('level', .45)),
                          ('skyTop', e['skyTop']), ('skyHor', e['skyHor']), ('sunSky', e['sunSky'])):
            if name in p: p[name] = val
        L = e['lights'] + sc.get('lights', [])
        L = L[:10]
        p['nL'] = len(L)
        for key, idx, pad in (('lPos', 0, (0, 0, 0)), ('lCol', 1, (0, 0, 0)), ('lDir', 2, (0, -1, 0))):
            p[key].write(np.array([l[idx] for l in L] + [pad] * (10 - len(L)), 'f4').tobytes())
        p['lCos'].write(np.array([l[3] for l in L] + [-2] * (10 - len(L)), 'f4').tobytes())
        self.shadow.use(1)

        temps = []
        def draw_all(mirror):
            p['mode'] = 0
            for name, m in dyn:
                p['model'].write(mat(m)); self.meshes[name][0].render()
            p['model'].write(mat(np.eye(4)))
            for data, texname, mode, *mm in sc.get('quads', []):
                vao, sv, vb = self._vao(data); temps.extend((vao, sv, vb))
                p['mode'] = mode
                p['model'].write(mat(mm[0] if mm else np.eye(4)))
                if texname: self.textures[texname].use(0)
                vao.render()
            p['model'].write(mat(np.eye(4)))
            p['mode'] = 3
            for data, texname in sc.get('cast', []):
                vao, sv, vb = self._vao(data); temps.extend((vao, sv, vb))
                self.textures[texname].use(0); vao.render()

        if e.get('reflect'):
            flip = np.diag([1., -1, 1, 1])
            self.mfbo.use(); ctx.viewport = (0, 0, W // 3, H // 3); self.mfbo.clear(.02, .015, .02, 1.)
            p['camera'].write(mat(vp @ flip)); p['eye'] = tuple(eye * (1, -1, 1)); p['clipY'] = .012
            p['reflectOn'] = 0.0; p['viewport'] = (W // 3, H // 3)
            draw_all(True)
        self.fbo.use(); ctx.viewport = (0, 0, W, H)
        self.fbo.clear(*e['fog'], 60.0)
        ctx.clear(*e['fog'], 60.0)
        self.mask.use(3)
        self.mcolor.use(2)
        p['camera'].write(mat(vp)); p['eye'] = tuple(eye); p['clipY'] = -100.0
        p['reflectOn'] = 1.0 if e.get('reflect') else 0.0; p['viewport'] = (W, H)
        draw_all(False)
        raw = np.frombuffer(self.color.read(), 'f4').reshape(H, W, 4)[::-1].copy()
        m4 = np.frombuffer(self.mask.read(), 'u1').reshape(H, W, 4)[::-1]; mask = (m4[:, :, 0] > 252) & (m4[:, :, 1] < 3)
        # volumetric cones: additive pass into a separate buffer-free composite
        cones = None
        if sc.get('cones'):
            self.mfbo.use(); ctx.viewport = (0, 0, W // 3, H // 3); self.mfbo.clear(0, 0, 0, 0)
            p['camera'].write(mat(vp)); p['eye'] = tuple(eye); p['clipY'] = -100.0; p['mode'] = 4
            p['model'].write(mat(np.eye(4)))
            ctx.disable(gl.DEPTH_TEST); ctx.enable(gl.BLEND); ctx.blend_func = gl.ONE, gl.ONE
            for data, a in sc['cones']:
                vao, sv, vb = self._vao(data); temps.extend((vao, sv, vb))
                p['alphaMul'] = a; vao.render()
            puff = np.frombuffer(self.mcolor.read(), 'f4').reshape(H // 3, W // 3, 4)[::-1]
            near = cv2.resize(raw[:, :, 3], (W // 3, H // 3), interpolation=cv2.INTER_NEAREST)
            depth = puff[:, :, 3] / (puff[:, :, 2] / .98 + 1e-6)
            cones = puff[:, :, :3] * (near > depth - 1.2)[:, :, None]
            ctx.disable(gl.BLEND); ctx.enable(gl.DEPTH_TEST)
        for o in temps: o.release()
        return self.post(raw, mask, cones, sc)

    def post(self, raw, mask, cones, sc):
        W, H = self.W, self.H; k = W / 1080
        raw = np.nan_to_num(raw, nan=0.0, posinf=20.0, neginf=0.0)
        col = raw[:, :, :3]; dist = np.maximum(raw[:, :, 3], .05)
        scene = ~mask
        half = (W // 2, H // 2)
        inv = 1.0 / dist
        # ambient occlusion from the depth buffer (darken pixels deeper than their neighbours)
        ih = cv2.resize(inv, half, interpolation=cv2.INTER_AREA)
        blur = cv2.resize(cv2.boxFilter(ih, -1, (0, 0) if False else (max(3, int(22 * k)) | 1,) * 2), (W, H))
        occ = np.clip((blur - inv) / (inv + 1e-6) - .006, 0, .12)
        ao = 1 - occ * 2.6
        col = col * np.where(scene, ao, 1.0)[:, :, None]
        # ink outline on geometry silhouettes
        d = cv2.Laplacian(inv, cv2.CV_32F, ksize=1)
        edge = np.clip((np.abs(d) / (inv + 1e-6) - .025) * 9, 0, 1)
        edge[cv2.dilate(mask.astype('u1'), np.ones((3, 3), 'u1')) > 0] = 0
        if k > .6: edge = cv2.GaussianBlur(edge, (3, 3), .8)
        col = col * (1 - .55 * edge[:, :, None])
        if cones is not None:
            c = cv2.GaussianBlur(cv2.resize(np.ascontiguousarray(cones), (W, H)), (0, 0), 3 * k + .5)
            col = col + c * np.where(mask, .25, 1.0)[:, :, None]
        # bloom
        q = cv2.resize(np.maximum(col - 1.0, 0) * scene[:, :, None], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bloom = cv2.GaussianBlur(q, (0, 0), 4 * k + .5) * .7 + cv2.GaussianBlur(q, (0, 0), 16 * k + 1) * .6
        col = col + cv2.resize(bloom, (W, H)) * .55
        # filmic curve and grade (scene only, faces stay pure white)
        x = col * sc['env'].get('exposure', 1.0)
        x = np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
        x = cv2.pow(x, 1 / 2.2)
        lum = x @ np.array([.299, .587, .114], 'f4')
        lum = lum[:, :, None]
        x = lum + (x - lum) * 1.12
        x += (1 - lum) * np.array([-.004, .004, .028], 'f4') + lum * np.array([.022, .008, -.018], 'f4')
        out = np.where(mask[:, :, None], raw[:, :, :3], x).astype('f4')
        # depth of field
        focus = sc.get('focus') or float(np.linalg.norm(np.subtract(sc['eye'], sc['target'])))
        ap = sc.get('aperture', .9)
        coc = np.clip((np.abs(1 / dist - 1 / focus) - .035 / focus) * focus * ap * 1.7, 0, 1).astype('f4')
        coc = cv2.GaussianBlur(coc, (0, 0), 2.5 * k + .5)
        if coc.max() > .03:
            small = cv2.resize(out, half, interpolation=cv2.INTER_AREA)
            b1 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.2 * k + .3), (W, H))
            b2 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6.0 * k + .5), (W, H))
            a = np.clip(coc * 2, 0, 1)[:, :, None]; b = np.clip(coc * 2 - 1, 0, 1)[:, :, None]
            out = out + (b1 - out) * a
            out = out + (b2 - out) * b
        yy = np.linspace(-1, 1, H, dtype='f4')[:, None]; xx = np.linspace(-1, 1, W, dtype='f4')[None, :]
        out = out * (1 - .16 * np.clip((xx * xx * .55 + yy * yy * .6) - .25, 0, 1))[:, :, None]
        return (np.clip(out, 0, 1)[:, :, ::-1] * 255 + .5).astype('u1')
