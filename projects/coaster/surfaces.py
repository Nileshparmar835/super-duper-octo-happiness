"""Renderer-side geometry and deterministic tileable material maps for the park."""
import numpy as np
import cv2

def maps(ctx):
    # Base colour and roughness in one RGBA array, tangent normals and metal in another.
    rng=np.random.default_rng(835)
    def field(size):
        a=rng.random((size,size),dtype='f')
        coords=np.arange(256,dtype='f')*size/256
        return cv2.remap(a,*np.meshgrid(coords,coords),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    chip,grit,fine,stain=field(12),field(62),field(256),field(5)
    rust=np.clip((.48*chip+.37*stain+.15*grit-.57)*7,0,1)
    albedo=[];normal=[]
    for height,tint,rough,metal,amp in [
        (.6*grit+.4*fine,[1,.97,.93],.66+.25*fine,0,.46),
        (.3*grit+.7*fine,[.83,.87,.93],.39+.42*grit,0,.8),
        (.52*rust+.48*fine,[1,1,1],.24+.56*rust,.88*(1-rust),.24),
        (fine,[.94,.99,1],.055+.023*chip,0,.012),
        (.72*chip+.28*fine,[1,.98,.95],.45+.29*grit,0,.28)]:
        rgb=(.77+.19*height+.095*stain)[:,:,None]*np.array(tint)
        if np.ndim(metal):
            rgb=rgb*(1-rust[:,:,None])+np.array([.93,.44,.21])*rust[:,:,None]
        dx,dy=[amp*(np.roll(height,1,k)-np.roll(height,-1,k)) for k in (1,0)]
        n=np.dstack([dx,dy,np.ones_like(dx)])
        n/=np.linalg.norm(n,axis=2,keepdims=True)
        albedo.append(np.dstack([rgb,rough]))
        normal.append(np.dstack([.5+.5*n,np.broadcast_to(metal,height.shape)]))
    def upload(layers):
        tex=ctx.texture_array((256,256,len(layers)),4,np.clip(np.array(layers)*255,0,255).astype('u1').tobytes())
        tex.build_mipmaps()
        return tex
    return upload(albedo),upload(normal)

def bevel():
    # Six face grids projected onto a rounded cube. The outer rings share edge normals.
    geo=dict(p=[],n=[],u=[],idx=[])
    grid=[-.5,-.459,.459,.5]
    for axis in range(3):
        for side in [-1,1]:
            start=len(geo['p'])//3
            for j,y in enumerate(grid):
                for i,x in enumerate(grid):
                    p=np.roll([side*.5,x,y],axis)
                    core=np.clip(p,-.459,.459)
                    n=p-core
                    n/=np.linalg.norm(n)
                    geo['p'].extend(core+.041*n)
                    geo['n'].extend(n)
                    geo['u'].extend([x+.5,y+.5])
                    a=start+j*4+i
                    if i*j:geo['idx'].extend([a-5,a-4,a,a-5,a,a-1])
    return geo

def dress(groups,shot):
    detail=bevel()
    props=[]
    def box(pos,scale,color,lit=0):
        m=np.diag([*scale,1.])
        m[:3,3]=pos
        props.append([*m.T.flatten(),*color,lit,1])
    iron=(.21,.22,.25)
    concrete=(.57,.56,.55)
    if 5<=shot<=7:
        for x in [-1.94,1.7]:
            for z in [-2.12,.55]:
                box((x,3.32,z),(.26,.1,.42),iron)
                box((x,3.24,z),(.18,.07,.33),(1.,.67,.24),2)
                for s in [-1,1]:
                    box((x+s*.097,3.235,z),(.013,.11,.37),iron)
        for j in range(21):
            z=-3.18+j*.29
            box((-.333,.506,z),(.065,.014,.208),(.96,.67,.17))
            for x in [-2.18,-.41]:
                box((x,.508,z),(.022,.014,.022),iron)
    if 8<=shot<=13:
        for x,z in [(-2.33,-3.6),(2.53,-5.8),(-3.32,-9.1),(3.6,-12.)]:
            box((x,.18,z),(.42,.36,.42),concrete)
            box((x,1.73,z),(.08,3.14,.08),iron)
            box((x,3.28,z),(.42,.08,.36),iron)
            box((x,3.16,z),(.28,.17,.23),(1.,.58,.18),2)
            for s in [-1,1]:
                box((x+s*.135,3.17,z),(.026,.23,.26),iron)
    if shot in (21,22):
        for g in groups:
            if (g.get('motion') or {}).get('name')=='car':
                for item in g['items']:
                    if item[16]>.96 and .85<item[17]<.96 and item[18]<.7:item[19]=2
    if props:groups.append(dict(**detail,items=props,frames=[]))
    extra=[]
    for g in groups:
        if len(g['p'])!=72 or len(g['idx'])!=36:continue
        items=np.asarray(g['items'])
        scales=np.linalg.norm(items[:,:12].reshape(-1,3,4),axis=2)
        mask=(np.abs(items[:,12:15]).max(1)<16)&(scales.min(1)>.055)&(scales.max(1)<4)&(scales.max(1)/np.maximum(.001,scales.min(1))<15)
        if mask.any():
            if mask.all():g.update(detail)
            else:
                extra.append({**g,**detail,'items':items[mask]})
                g['items']=items[~mask]
    groups.extend(extra)
