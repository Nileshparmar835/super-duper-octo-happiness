import buildWorld from './technical.js'
import * as T from '../../engine/web/lib/three.module.js'
import {portrait} from './web/toon.js'

const W=540,H=960
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
renderer.setSize(W,H)
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
const V=(...a)=>new T.Vector3(...a)
const TAU=2*Math.PI
const cream=0xfafaff, steel=0x292638, red=0xd82624
const cube=new T.BoxGeometry(), sphere=new T.SphereGeometry(1,12,9)
const materials=new Map()
let scene,camera,seed,night,shot,animated
function random(){
  seed=(Math.imul(1664525,seed)+1013904223)>>>0
  return seed/4294967296
}
function material(color,lit=true){
  const key=color+'-'+lit
  if(!materials.has(key)) materials.set(key,lit ? new T.MeshStandardMaterial({color}) : new T.MeshBasicMaterial({color}))
  return materials.get(key)
}
function place(geo,col,x,y,z,w,h,d){
  const obj=new T.Mesh(geo,col.isMaterial?col:material(col))
  obj.position.set(x,y,z)
  obj.scale.set(w,h,d)
  scene.add(obj)
  return obj
}
const box=(...a)=>place(cube,...a)
const ball=(...a)=>place(sphere,...a)
function beam(col,a,b,r){
  const p=a.clone().lerp(b,.5)
  const m=box(col,...p,r,r,a.distanceTo(b))
  m.lookAt(b)
  return m
}
function card(canvas,x,y,z,w,h){
  const map=new T.CanvasTexture(canvas)
  map.colorSpace=T.SRGBColorSpace
  const m=new T.MeshBasicMaterial({map,transparent:true,alphaTest:.04,fog:false})
  return place(new T.PlaneGeometry(),m,x,y,z,w,h,1)
}
function actor(role,x,y,z,expr,pose={},scale=1,flip=false){
  const a=card(portrait(role,{expr,...pose}),x,y+1.125*scale,z,1.2*scale,2.4*scale)
  a.userData.cast={role,expr,pose,flip};
  // Bind the actor and its floor shadows to the same travel path.
  const track=pose.travel
  if(track) {
    if(!['walk','run'].includes(track.gait)||!Array.isArray(track.delta)||track.delta.length!==3||
       !track.delta.every(Number.isFinite)||!(track.start>=0&&track.end<=1&&track.start<track.end))
      throw Error('Use walk/run, a 3D delta and an ordered shot interval for '+role)
    a.userData.motion={name:'gait:'+scene.children.length,pivot:[x,y,z],...track}
  }
  if(!flip){const shadow=ball(new T.MeshBasicMaterial({color:0x161828,transparent:true,opacity:.32}),x+.48*scale,y+.001,z-.33*scale,.78*scale,.006,.14*scale);shadow.rotation.y=.56}
  if(flip) a.rotation.z=Math.PI
  else ball(new T.MeshBasicMaterial({color:0x271929,transparent:true,opacity:.19}),x,y-.005,z,.24*scale,.006,.068*scale)
  if(track)for(const m of scene.children.slice(scene.children.indexOf(a)+1))m.userData.motion=a.userData.motion
}
function sign(str,x,y,z,w,h,bg,fg){
  const c=document.createElement('canvas')
  c.width=1024;c.height=256
  const g=c.getContext('2d')
  g.fillStyle=bg;g.fillRect(0,0,1024,256)
  g.fillStyle=fg;g.textAlign='center';g.font='156px Lilita'
  g.fillText(str,512,184,980)
  return card(c,x,y,z,w,h)
}
function park(){
  scene.fog=new T.FogExp2(night?0x26376c:0xc1ddfa,night?.017:.009)
  const sky=document.createElement('canvas')
  sky.width=W;sky.height=H
  const g=sky.getContext('2d'),grad=g.createLinearGradient(0,0,0,H*.73)
  grad.addColorStop(0,night?'#081032':'#1243a5')
  grad.addColorStop(.68,night?'#203e89':'#64b1fa')
  grad.addColorStop(1,night?'#73699d':'#ffeecc')
  g.fillStyle=grad;g.fillRect(0,0,W,H)
  if(night){
    g.fillStyle='#daeaff'
    for(let i=0;i<180;i++)g.fillRect(random()*W,random()*560,random()*2,2)
    g.shadowColor='#abc9ff';g.shadowBlur=44
    g.beginPath();g.arc(384,175,31,0,TAU);g.fill()
  }
  g.shadowBlur=0
  if(night){
    for(let i=0;i<20;i++){
      const u=random()*W,v=random()*410
      const mist=g.createRadialGradient(u,v,0,u,v,100)
      mist.addColorStop(0,'#92acfe21');mist.addColorStop(1,'#b4c0ee00')
      g.fillStyle=mist;g.fillRect(u-100,v-100,200,200)
    }
  }
  scene.background=new T.CanvasTexture(sky)
  scene.background.colorSpace=T.SRGBColorSpace
  scene.add(new T.HemisphereLight(night?0x6986ea:0xfffaff,night?0x47417e:0xe0e4ff,night?1.1:1.72))
  const sun=new T.DirectionalLight(night?0xa4c3ff:0xfff6e4,night?1.3:2.25)
  sun.position.set(-9,11,5);scene.add(sun)
  sun.castShadow=true
  sun.shadow.mapSize.set(2048,2048)
  Object.assign(sun.shadow.camera,{left:-12,right:12,bottom:-12,top:12,far:52})
  sun.shadow.normalBias=.012
  sun.shadow.bias=-.00025
  const turf=document.createElement('canvas')
  turf.width=turf.height=512
  const ctx=turf.getContext('2d')
  ctx.fillStyle=night?'#32465d':'#529d34'
  ctx.fillRect(0,0,512,512)
  for(let n=0;n<38000;n++){
    ctx.fillStyle=n%2?'#23341444':'#e1d27836'
    ctx.fillRect(random()*512,random()*512,1+random()*4,1+random()*3)
  }
  const grass=new T.CanvasTexture(turf)
  grass.colorSpace=T.SRGBColorSpace
  grass.wrapS=grass.wrapT=T.RepeatWrapping
  grass.repeat.set(24,24)
  box(new T.MeshStandardMaterial({map:grass}),0,-.15,0,200,.28,200)
  landscape()
  if(!window.exportMovie)meadow()
}
function loop(x,y,z,rx,ry,col,lights=false){
  const at=(t,d=0,h=0)=>V(x+(rx+h)*Math.sin(t),y+ry-(ry+h)*Math.cos(t),z+d+1.3*(t/TAU-.5))
  const trim=lights?0x141326:col===cream?0x99a8c6:0x504a4d
  for(const d of [-.53,.53]){
    for(const h of [.12,.265]){
      const curve=new T.CatmullRomCurve3(Array.from({length:121},(_,i)=>at(i*TAU/120,d,h)))
      place(new T.TubeGeometry(curve,180,.017,6),trim,0,0,0,1,1,1)
    }
    for(let i=0;i<56;i++){
      const t=i*TAU/56
      beam(trim,at(t,d),at(t,d,.28),.019)
      beam(trim,at(t,d,.22),at(t+TAU/56,d),.012)
    }
  }
  for(let d of [-.47,.47]){
    const points=Array.from({length:101},(_,i)=>at(i*TAU/100,d))
    const path=new T.CatmullRomCurve3(points)
    place(new T.TubeGeometry(path,180,.047,8),col,0,0,0,1,1,1)
  }
  for(let i=0;i<112;i++){
    const t=TAU*i/112
    beam(col,at(t,-.55),at(t,.55),.044)
    if(lights){
      const p=at(t,.62)
      if(i%14===0)ball(material(0xffffff,false),...p,.052,.052,.052)
      ball(material([0xff4742,0xffde6b,0x45f8a7,0x659aff][i%4],false),...p,.039,.039,.039)
    }
  }
  for(let s of [-1,1]){
    let a=x+s*(rx+.15)
    for(let b of [-.15,.15]){
      box(trim,a+b,ry*.8,z-.6,.039,ry*1.6,.039)
      box(trim,a+b,ry*.8,z-.95,.039,ry*1.6,.039)
      box(0x92867b,a+b,.09,z-.76,.26,.18,.56)
      for(let i=0;i<16;i++)beam(trim,V(a+b,i*.1*ry,z-.95),V(a+b,(i+1)*.1*ry,z-.6),.022)
    }
    for(let i=0;i<12;i++)beam(trim,V(a+(-1)**i*.15,i*ry*.13,z-.6),V(a-(-1)**i*.15,(i+1)*ry*.13,z-.6),.025)
    beam(col,V(a,ry*1.6,z-.6),at(s===1?2.16:TAU-2.16),.08)
  }
  for(let d of [-.47,.47])box(col,x,y,z+d,50,.083,.073)
  for(let i=-11;i<=11;i++){
    for(let d of [-.47,.47])box(trim,x+i*1.4,y*.5,z+d,.06,y,.06)
    box(0xb8b3a9,x+i*1.4,.055,z,.28,.11,1.44)
  }
  for(let i=-50;i<=50;i++)box(col,x+i*.46,y-.07,z,.09,.1,1.2)
}
function wheel(x,y,z,r){
  for(const d of [-.26,.26])for(const ratio of [1,.93,.68])
    place(new T.TorusGeometry(r*ratio,.026,6,80),ratio===1?0xffca58:cream,x,y,z+d,1,1,1)
  for(let i=0;i<20;i++){
    const p=V(x+r*Math.cos(i*TAU/20),y+r*Math.sin(i*TAU/20),z)
    beam(i%2?cream:red,V(x,y,z),p,.031)
    beam(0x977f5e,p,V(x+r*.68*Math.cos((i+1)*TAU/20),y+r*.68*Math.sin((i+1)*TAU/20),z+.26),.018)
    box(steel,p.x,p.y+.12,z,.53,.08,.49)
    box([red,0xfabc35,0x238ac9][i%3],...p,.54,.42,.5)
  }
  for(let s of [-1,1])beam(cream,V(x+s*r*.5,0,z+.4),V(x,y,z+.4),.15)
  ball(red,x,y,z+.4,.45,.45,.3)
}
function deck(y,w=5){
  const boards=['#dab989','#d6b489','#dfc59b'].map(c=>grain(c,.21,true))
  for(let i=-12;i<10;i++)box(boards[(i+12)%3],0,y-.06,i*.19,w,.12,.186)
  for(let s of [-1,1])box(steel,s*(w/2-.1),y/2,0,.14,y,.14)
}
function light(x,y,z){
  const l=new T.PointLight(0xffc88c,11,6)
  l.position.set(x,y,z);scene.add(l)
}
function cart(x,y,z,up){
  const s=up?-1:1
  const paint=grain(up?'#781609':night?'#570e1a':'#d43421',.065)
  paint.roughness=.23
  box(paint,x,y,z,1.65,.72,1.22)
  for(let k of [-1,1]){
    const panel=box(paint,x+k*.819,y,z,.108,.68,1.21)
    panel.rotation.z=-k*.12
    box(0x3c2832,x+k*.86,y+.25*s,z,.048,.047,1.25)
    for(let d of [-1,1])ball(0xe5c388,x+k*.873,y+.16*s,z+d*.47,.033,.043,.043)
  }
  box(0x3b2732,x,y-s*.4,z,1.79,.09,1.27)
  for(let i of [-1,1]){
    box(steel,x+i*.77,y,z+.65,.05,.84,.041)
    for(let k of [-1,1])ball(0xb4b4ae,x+i*.77,y+k*.29,z+.68,.032,.032,.024)
    box(steel,x+i*.88,y,z,.035,.07,1.27)
    if(up)beam(steel,V(x+i*.75,y-.4,z+.59),V(x+i*.28,y-.9,z+.37),.06)
  }
  for(let d of [-.39,.39]){
    box(0xa67747,x,y+d,z,1.76,.023,1.27)
    for(let b of [-.65,.65])ball(steel,x+b,y-s*.52,z+d,.19,.19,.18)
  }
  if(up)sign('UPSIDE-DOWNER',x,y,z+.66,1.41,.32,'#631716','#fff3cf').rotation.z=up?Math.PI:0
}
function view(pos,target,fov=40){
  camera=new T.PerspectiveCamera(fov,W/H,.035,150)
  camera.position.set(...pos)
  camera.lookAt(...target)
}
export function still(id){
  seed=777;shot=id;animated=[]
  night=id>=5&&id<=13
  scene=new T.Scene()
  if(buildWorld && window.exportMovie){
    night=false
    const path=buildWorld({id,T,scene,box,ball,beam,sign,actor,place,V})
    if(!path || path.scene!==id || !(path.fov>0 && path.fov<180))
      throw new Error('Check the technical camera for scene '+id)
    view(path.eye,path.target,path.fov)
    return pack(path)
  }
  park()
  switch(id){
    case 3:
    case 2:
      box(0xd33a30,0,5.01,-.6,5,.012,.12)
      view([.28,7.33,5.83],[0,6.50,0])
      loop(-6.11,.4,-2.7,5.15,5.5,steel)
      wheel(7,2,-18,1.8)
      deck(5,2.62)
      actor('owner',id===2?.38:.16,5,0,id===3?'bored':'grin',{R:id===3?'hang':'hip'},1.02)
      if(id===3){
        view([.19,6.53,1.86],[.16,6.45,0],49)
        box(0x633919,.14,6.01,.23,.82,.37,.14)
        box(0xe0bc70,.14,6.04,.314,.72,.25,.02)
        for(let i=0;i<4;i++)box(0x70a55b,.15,6.02+i*.037,.326,.52,.032,.022)
      }
      box(0xe8d3a1,-.69,5.48,-.27,.067,.96,.067)
      box(0xe8d3a1,.32,5.95,-.27,2.02,.045,.045)
      break
    case 4:
      box(grain('#ac7954',.38),0,.002,0,6,.012,3.2)
      view([.54,1.81,7.32],[0,2.14,0])
      loop(.05,.4,-12,3.14,3.14,cream)
      wheel(4.74,2.45,-18,2.13)
      actor('rival',.59,.012,.41,'challenge',{R:'hip',L:'point',look:-.6},1.06)
      board();crane()
      break
    case 5:
    case 7:
    case 6:
      for(let i=0;i<24;i++)box(0xb28567,-1.28,.43,2+i*.19,2.2,.1,.18)
      view([-1.28,2.63,8.1],[0,1.48,-1])
      stationTrim();ballast()
      for(let i=-15;i<11;i++)box(0xc0926b,-1.34,.443,i*.19,1.94,.113,.187)
      actor('owner',-1.15,.5,-2.24,id===7?'smirk':'grin',{R:'hip'},.77)
      for(let s of [-1,1]){
        box(steel,.55+s*.56,.58,3.38,.1,.13,11.24)
        box(steel,s*1.95,1.8,-2.5,.14,3.6,.14)
      }
      for(let i=-5;i<14;i++)box(0x886748,.55,.5,i*.45,1.5,.12,.18)
      box(steel,0,3.73,0,5,.1,6);canopy(3.58)
      sign('OPENING TOMORROW',-.19,id===7?2.59:2.76,-2.75,3.91,.57,'#d8caba','#8d2021')
      for(let i=-7;i<=7;i++)ball(material(0xffefb1,false),i*.3,3.4,-2,.045,.045,.045)
      if(id===7){view([-1.54,1.64,1.39],[-1.03,1.88,-2.24],49);break}
      if(id===5)view([-1.64,2.49,5.92],[-.22,1.54,-1.3],48)
      moving('test',[.52,1.08,-.58],()=>{
      cart(.52,1.08,-.58,false)
      upholstery(.52,1.84,-.92,1.47,.68)
      for(let i=0;i<16;i++){
        place(new T.TorusGeometry(.118,.023,5,16),steel,.58+Math.sin(i*.33)*.09,1.52+i*.034,-.34,1,1,1).rotation.x=1.44
      }
      for(let s of [-1,1])box(cream,.52+s*.76,1.85,-.98,.09,.71,.08).rotation.z=-s*.21
      box(cream,.52,2.18,-.98,1.72,.08,.1)
      for(let i=0;i<3;i++)ball(0x503520,.41+i*.1,1.82,-.215,.027,.028,.03)
      box(0x3c3e52,.55,1.54,-.57,1.27,.12,.72)
      ball(0xb37e49,.19,1.59,-.46,.2,.098,.18)
      })
      if(id===6)view([-1.46,2.63,5.47],[.04,1.65,-1.3],48)
      light(-.8,2.83,.55)
      break
    case 12:
    case 13:
      dirt()
      if(id===12)view([2.2,4.2,16],[0,4.67,-4],43)
      else view([-.6,1.18,6.9],[0,2.12,-.5],49)
      loop(0,1.48,-4,2.7,4.65,0x8997bd,true)
      actor('rival',.09,.02,0,'plot',{look:-1,L:'hold',R:'hip',headTilt:-12},id===12?.68:.89)
      if(id===12)actor('owner',-.94,0,1.4,'think',{headTilt:-14},.63)
      light(.3,1.35,.65)
      for(let s of [-1,1])beam(steel,V(-.03,1.18,.05),V(s*2.72,6,-3.6),.017)
      break
    case 14:
    case 15:fair(id);break
    case 16:
    case 17:
      view([-.32,2.82,5.69],[0,1.85,0])
      deck(.45)
      wheel(-10,3,-14,2)
      for(let s of [-1,1])box(steel,1.45*s,1.8,-1,.13,3.6,.13)
      canopy(3.45);upholstery(0,1.05,-.39,1.62,1.11)
      actor(id===16?'rival':'owner',0,.45,0,id===16?'plot':'smile',{R:'hold',L:'hold'})
      if(id===16){
        view([-1.05,2.34,7],[-.75,1.81,0],42)
        for(let i=0;i<8;i++)actor(['guest','visitor','fan','kid'][i%4],-1.21-(i%3)*.53,.45,-.43-Math.floor(i/3)*.63,'grin',{R:i%2?'wave':'hang'},.82)
        sign('FIRST!',-1.44,1,1.42,.79,.37,'#ffd469','#9d290d')
      }
      box(steel,0,1.28,.48,1.8,.07,.09)
      for(let s of [-1,1])beam(steel,V(s*.89,1.08,1.87),V(s*.81,1.66,.46),.07)
      box(0x493d39,0,.91,-.45,1.63,1.51,.1)
      cart(0,.72,1.34,false)
      for(let s of [-1,1]){
        box(0x602826,.74*s,1.15,1.34,.078,.03,1.32)
        beam(steel,V(.79*s,.81,.69),V(.79*s,1.79,-.41),.087)
      }
      box(new T.MeshBasicMaterial({color:0x83ccdd,transparent:true,opacity:.17}),0,1.21,.56,1.58,.59,.012)
      break
    case 23:
    case 25:
    case 24:
      view([5.1,5.1,15.3],[0,4.27,0],51)
      loop(0,.44,0,3.56,3.56,cream)
      wheel(1.2,3,-13,2.6)
      if(id===23)view([9,3.2,27],[0,3.5,0],44)
      if(id===25)view([-3.1,2.21,6],[.36,1.01,0],43)
      if(id===25||id===24)moving("circle",[0,.44,0],()=>cart(0,1.09,0,false))
      break
    case 28:
      view([3.95,6.68,4.18],[0,7.16,0],48)
      loop(0,.45,0,1.87,4.16,steel)
      const arc=Array.from({length:41},(_,i)=>V(1.87*Math.sin(i*.03-.6),4.61+4.16*Math.cos(i*.03-.6),.51))
      place(new T.TubeGeometry(new T.CatmullRomCurve3(arc),64,.069,8),material(0xffbd4d,false),0,0,0,1,1,1)
      moving('float',[0,8.77,0],()=>{
      actor('owner',0,6.47,.08,'beam',{R:'hold',L:'hold'},.956,true)
      cart(0,8.11,.04,true)})
      break
    default:extra(id)
      break
  }
  if(window.exportMovie)return pack()
  batch()
  renderer.render(scene,camera)
  scene.traverse(o=>{
    if(o.isInstancedMesh)o.dispose()
    if(o.geometry && ![cube,sphere].includes(o.geometry))o.geometry.dispose()
    if(o.material?.map){o.material.map.dispose();o.material.dispose()}
  })
  scene.background.dispose()
  return finish()
}

// Batch repeated geometry while preserving the individual 3D transforms.
function batch(){
  const groups=new Map()
  for(const m of [...scene.children]){
    if(!m.isMesh || m.material.transparent) continue
    m.castShadow=m.receiveShadow=true
    if(m.geometry!==cube && m.geometry!==sphere)continue
    const k=m.geometry.id+':'+m.material.id
    if(!groups.has(k))groups.set(k,[])
    groups.get(k).push(m)
  }
  for(const list of groups.values()){
    if(list.length<4)continue
    const first=list[0],mesh=new T.InstancedMesh(first.geometry,first.material,list.length)
    mesh.castShadow=mesh.receiveShadow=true
    list.forEach((m,i)=>{m.updateMatrix();mesh.setMatrixAt(i,m.matrix);scene.remove(m)})
    scene.add(mesh)
  }
}
function grain(base,amount,wood=false){
  const c=document.createElement('canvas');c.width=512;c.height=256
  const g=c.getContext('2d')
  g.fillStyle=base;g.fillRect(0,0,512,256)
  for(let i=0;i<17000;i++){
    g.fillStyle=random()<.52?'#321421':'#fff2c9'
    g.globalAlpha=amount*random()
    g.fillRect(random()*512,random()*256,wood?random()*72:random()*7,wood?1:random()*5)
  }
  const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace
  map.wrapS=map.wrapT=T.RepeatWrapping
  return new T.MeshStandardMaterial({map})
}
function meadow(){
  const blade=new T.ConeGeometry(1,1,3)
  const n=14500,tufts=new T.InstancedMesh(blade,material(0xffffff),n)
  const o=new T.Object3D()
  for(let i=0;i<n;i++){
    const x=random()*23-11.5,z=random()*24-15
    const size=.04+random()*.22
    o.position.set(x,.35*size,z)
    if(night&&Math.abs(x)<.56)o.position.y=-.17
    o.rotation.set(random()-.5,random()*6,random()-.5)
    o.scale.set(.013,size,.013);o.updateMatrix()
    tufts.setMatrixAt(i,o.matrix)
    tufts.setColorAt(i,new T.Color().setHSL(.18+random()*.13,.42,.16+random()*.26))
  }
  tufts.receiveShadow=true;scene.add(tufts)
  for(let i=0;i<100;i++){
    let x=random()*50-25,z=-10-random()*28,r=.18+random()*.48
    box(0x75502e,x,r,z,.08,2*r,.08)
    for(let j=0;j<16;j++){
      const a=random()*TAU,t=random()
      ball([0x205520,0x508c28,0x8cbd43,0x377136][j%4],x+Math.sin(a)*r*t,1.9*r+r*random(),z+Math.cos(a)*r*t,.34*r,.5*r,.34*r)
    }
  }
}
function crane(){
  const a=V(3.62,5.11,-11.75),b=V(-.55,8.18,-11.8)
  const offset=V(.092,.132,0)
  for(let s of [-1,1])beam(0xffb72d,a.clone().addScaledVector(offset,s*.5),b.clone().addScaledVector(offset,s*.5),.047)
  for(let i=0;i<30;i++){
    const p=u=>a.clone().lerp(b,u/30).addScaledVector(offset,(-1)**u*.5)
    beam(0xd58619,p(i),p(i+1),.024)
  }
  beam(steel,b,V(-.55,6.48,-11.8),.013)
  box(steel,-.55,6.75,-11.8,.085,.16,.05)
  beam(steel,V(3.62,0,-11.75),a,.13)
  beam(steel,V(3.62,3,-11.75),V(2.14,5.98,-11.75),.061)
}
function board(){
  const x=-.82
  const c=document.createElement('canvas');c.width=800;c.height=500
  const g=c.getContext('2d')
  g.fillStyle='#081c33';g.fillRect(0,0,800,500)
  for(let i=0;i<800;i+=20){
    g.fillStyle='#304866';g.fillRect(i,0,1,500);g.fillRect(0,i,800,1)
  }
  g.strokeStyle='#7caccf';g.lineWidth=2
  for(let r of [152,162]){
    g.beginPath();g.arc(474,221,r,0,TAU);g.stroke()
  }
  for(let i=0;i<80;i++){
    g.save();g.translate(474,221);g.rotate(TAU*i/80);g.fillStyle='#92abc1';g.fillRect(151,0,13,2);g.restore()
  }
  g.strokeRect(14,12,772,475);g.strokeRect(21,413,759,67)
  g.fillStyle='#adc6d9';g.fillRect(50,382,700,3);g.fillRect(474,35,1,360)
  g.font='bold 30px sans-serif';g.fillStyle='#ffa785'
  g.fillText('FLAWLESS',38,72);g.fillText('LOOP',38,107)
  g.font='16px monospace';g.fillStyle='#a4bcd4';g.fillText('ELEVATION   /   01                          SCALE  1 : 100',35,455)
  box(0xe9bc80,x,1.5,.045,1.69,1.12,.1)
  card(c,x,1.5,.101,1.61,1.035)
  for(let s of [-1,1]){
    beam(cream,V(x+s*.69,.03,.07),V(x+s*.43,2.11,-.23),.087)
    beam(cream,V(x+s*.59,0,-.92),V(x+s*.46,1.8,-.24),.07)
    box(cream,x+s*.6,.1,-.38,.13,.15,1.22)
  }
  box(cream,x,.32,-.18,1.26,.07,.07)
  box(cream,x,.93,.08,1.73,.08,.22)
}
function balloon(x,y,z,size,color){
  ball(color,x,y,z,size,size*1.19,size)
  ball(color,x,y-size*1.18,z,.12*size,.18*size,.12*size)
  beam(steel,V(x,y-size,z),V(x+.1,y-size-1.5,z),.009)
}
function fair(id){
  const close=id===14
  if(close)view([-.25,1.89,6.35],[0,1.74,0],46)
  else view([-.15,2.96,6.98],[0,3.02,-2],48)
  loop(0,.41,-25,3.38,3.38,cream)
  wheel(6.86,4.28,-6.1,4.16)
  const brick=grain('#bd6a46',.22),road=grain('#d6b992',.26),runner=grain('#a60d27',.16)
  box(road,0,.018,-3,8,.07,21)
  box(runner,0,.069,-3,1.48,.023,21)
  for(let s of [-1,1]){
    box(0xffb646,s*.72,.082,-3,.018,.01,21)
    box(brick,s*2.56,.07,-3,1.75,.045,21)
    for(let i=-39;i<22;i++){
      box(0xe9af81,s*2.56,.095,i*.28,1.75,.004,.009)
      for(let j=0;j<3;j++)box(0xe9af81,s*(1.73+j*.56+(i%2)*.25),.095,i*.28+.14,.009,.003,.28)
    }
    for(let j=0;j<6;j++){
      const z=.4-2.23*j,x=s*2.65,col=[red,0xf0a022,0x1286af,0x149e7d][(j+(s+1))%4]
      box(col,x,.62,z,1.31,1.13,2.12)
      box(cream,x,1.23,z,1.51,.12,2.17)
      for(let d of [-1,1])box(steel,x-s*.57,1.85,z+d,.055,1.36,.055)
      for(let i=0;i<12;i++){
        box(i%2?cream:col,x,2.56,z-.99+i*.18,1.82,.095,.183).rotation.z=s*.23
        box(i%2?cream:col,x-s*.88,2.27,z-.99+i*.18,.09,.22,.183)
      }
      for(let k=0;k<7;k++)ball(k%2?red:0xf9cb32,x-s*.45,1.4,z-.8+k*.25,.094,.117,.092)
    }
    for(let i=0;i<7;i++){
      const z=-3.15-i*1.12-random()*.7
      actor(['fan','visitor','kid','guest'][i%4],s*(1.1+random()*.84),.09,z,i%2?'grin':'smile',{R:i%3?'hang':'wave'},.43+random()*.26)
    }
    box(steel,s*2.16,1.75,-10,.1,3.5,.1)
    for(let j=0;j<26;j++){
      const z=1-j*.45
      beam(steel,V(s*1.9,2.86,z),V(s*1.9,2.86,z-.45),.012)
      place(new T.ConeGeometry(.11,.26,4),[red,cream,0x226cca][j%3],s*1.9,2.73,z,1,1,1).rotation.z=Math.PI
    }
  }
  sign('GRAND OPENING',0,2.58,-10,4.3,.62,'#fff2cc','#dc3123')
  if(close){
    actor('guest',-.34,.084,.17,'smugsmile',{look:.55},.92)
    actor('kid',.45,.087,-.02,'smile',{R:'wave'},.58)
    balloon(.67,1.67,0,.16,red)
    balloon(1.09,2.91,-.8,.21,0x3069cf)
    balloon(.92,3.1,-.6,.21,0xfbbb0a)
  }else balloon(.17,3.93,-3.9,.46,0xff193c)
  for(let i=0;i<135;i++)box([cream,red,0xf7bf2a,0x52c4ef][i%4],random()*3-1.5,.087,random()*12-8,.04,.004,.024).rotation.y=random()*6
}
function finish(){
  const c=document.createElement('canvas');c.width=W;c.height=H
  const g=c.getContext('2d')
  g.filter='contrast(108%) saturate(111%)'
  g.drawImage(renderer.domElement,0,0)
  g.globalCompositeOperation='screen'
  g.globalAlpha=night?.32:.12
  g.filter='brightness(110%) contrast(190%) blur(9px)'
  g.drawImage(renderer.domElement,0,0)
  g.globalAlpha=1;g.globalCompositeOperation='source-over';g.filter='none'
  const shade=g.createRadialGradient(270,451,169,270,451,582)
  shade.addColorStop(0,'#11132900');shade.addColorStop(1,'#100f3038')
  g.fillStyle=shade;g.fillRect(0,0,W,H)
  const pixels=g.getImageData(0,0,W,H)
  for(let i=0;i<pixels.data.length;i+=4){
    const grit=(random()-.5)*10
    for(let j=0;j<3;j++) pixels.data[i+j]+=grit
  }
  g.putImageData(pixels,0,0)
  return c
}
function upholstery(x,y,z,w,h){
  const c=document.createElement('canvas');c.width=512;c.height=256
  const g=c.getContext('2d')
  g.fillStyle=night?'#ddccae':'#70757b';g.fillRect(0,0,512,256)
  g.strokeStyle='#332623';g.lineWidth=7;g.strokeRect(0,0,512,256)
  for(let i=0;i<19;i++){
    g.save();g.translate(random()*512,random()*256);g.rotate(random()*6)
    g.fillStyle=night?'#ce473a':'#833842'
    for(let j=0;j<5;j++){g.rotate(TAU/5);g.beginPath();g.ellipse(0,11,5,10,0,0,TAU);g.fill()}
    g.fillStyle='#ffbc6a';g.fillRect(-4,-4,8,8)
    g.restore()
  }
  card(c,x,y,z,w,h)
}
function canopy(y){
  for(let i=-5;i<=6;i++){
    box(0x455063,0,y,i*.5,5.4,.045,.49)
    for(let j=0;j<5;j++)box(0x737885,0,y-.035,i*.5+j*.098-.2,5.4,.033,.019)
    if(i%3===0)box(0x282637,0,y-.09,i*.5,5.4,.14,.11)
  }
  for(let s of [-1,1]){
    if(!night)beam(steel,V(s*1.45,y-.88,-1),V(s*.81,y-.06,-1),.071)
    box(steel,s*1.45,y-.13,0,.11,.18,5.8)
  }
}
function stationTrim(){
  const wood=grain('#ad7446',.26,true)
  for(let j=0;j<13;j++)box(j%5===2?0x8e3329:wood,-2.24+j*.157,.44,-.59,.153,.12,5.34)
  for(let i=0;i<6;i++)box(wood,-2.26,1.01,-3.2+i*.96,.074,1.08,.074)
  for(let y of [.84,1.49]){
    box(wood,-2.26,y,-.8,.075,.067,4.93)
    box(wood,-1.24,y,-3.15,2.02,.069,.068)
  }
  for(let x of [-2.24,-.31,2.07]){
    box(wood,x,1.98,-3.12,.12,3.12,.12)
    beam(wood,V(x,2.47,-3.12),V(x+.57,3.51,-3.12),.096)
  }
  for(let i=-2;i<3;i++)box(0xc18a54,0,3.44,i*1.27,5.22,.17,.14)
  const bend=(t,r,h)=>V(.55+4.7-r*Math.cos(t),h,-2.23-r*Math.sin(t))
  for(let i=0;i<37;i++){
    const a=i*.041
    for(let r of [4.14,5.26]){
      beam(steel,bend(a,r,.58),bend(a+.041,r,.58),.122)
      beam(0xbfc3d2,bend(a,r,.65),bend(a+.041,r,.65),.068)
    }
    if(i%2===0)beam(wood,bend(a,3.97,.49),bend(a,5.43,.49),.108)
  }
}
function ballast(){
  for(let i=-6;i<13;i++){
    for(let s of [-1,1]){
      box(0x333037,.55+s*.56,.595,i*.45,.2,.06,.17)
      ball(0xa7a0a7,.55+s*.47,.634,i*.45,.032,.021,.032)
      if(i%3===0)box(steel,.55+s*.57,.25,i*.45,.094,.5,.095)
    }
  }
  for(let s of [-1,1]){
    box(0xbec4d2,.55+s*.56,.655,2.63,.11,.016,9.75)
    box(steel,-1.28+s*.83,.84,1.4,.045,.78,.045)
    box(0x927049,-1.28+s*.83,1.25,-.51,.045,.055,3.9)
  }
  const wood=grain('#825941',.36,true)
  place(new T.CylinderGeometry(.25,.23,.5,16),wood,-.58,.75,-1.48,1,1,1)
  for(let y of [.6,.86,.99])place(new T.TorusGeometry(.254,.018,4,20),steel,-.58,y,-1.48,1,1,1).rotation.x=1.57
}

function moving(name,pivot,fn){
  const start=scene.children.length
  fn()
  for(const m of scene.children.slice(start))m.userData.motion={name,pivot}
}
function landscape(){
  // Rolling terrain beyond the park, with an open corridor around the track.
  const ground=new T.PlaneGeometry(190,102,120,68)
  ground.rotateX(-Math.PI/2)
  const attr=ground.attributes.position
  function rise(x,z){
    return (shot===0?.13:shot===4?.25:shot===1?.36:.58)*Math.max(0,Math.min(1,(-z-13)/40))*(6+3*Math.sin(.11*x+.05*z)+2*Math.cos(.19*z-.09*x))-.18
  }
  for(let i=0;i<attr.count;i++)attr.setY(i,rise(attr.getX(i),attr.getZ(i)-58))
  ground.computeVertexNormals()
  place(ground,night?0x52618a:0x80ac61,0,0,-58,1,1,1)
  const leaf=new T.IcosahedronGeometry(1,0)
  for(let i=0;i<330;i++){
    const x=random()*95-47,z=-14-random()*41,y=rise(x,z),r=.15+random()*.45
    box(0x694837,x,y+r,z,.08,2.4*r,.08)
    for(let k=0;k<8;k++){
      const a=k*2.4,h=random()*.9
      place(leaf,[0x1e531f,0x367826,0x4f8926,0x629940][k%4],x+Math.sin(a)*r*h,y+r*(2.5+random()),z+Math.cos(a)*h*r,.63*r,.73*r,.63*r)
    }
  }
  if(night)return
  if(shot>=18){
    const hill=new T.PlaneGeometry(162,90,100,52)
    hill.rotateX(-Math.PI/2)
    const a=hill.attributes.position
    for(let j=0;j<a.count;j++)a.setY(j,rise(a.getX(j),a.getZ(j)-60))
    hill.computeVertexNormals()
    place(hill,0x77985f,-60,-.02,0,1,1,1).rotation.y=Math.PI/2
    for(let k=0;k<220;k++){
      const x=-17-random()*38,z=random()*71-35,h=rise(-z,x),r=.23+random()*.53
      box(0x735038,x,h+r,z,.08,2*r,.08)
      for(let n=0;n<4;n++)place(leaf,[0x1c4d27,0x426826,0x537c2c,0x335e2b][n],x+r*Math.sin(2*n)*.56,h+r*(1.88+random()),z+r*Math.cos(2*n)*.56,r*.72,r*.82,r*.69)
    }
    box(0xa16d52,-14,.04,0,1.25,.06,70)
    for(let s of [-1,1])box(0xefddaf,-14+s*.53,.08,0,.055,.03,70)
    wheel(-20,3,-7,2.7)
    for(let j=0;j<24;j++){
      const z=-13+j*1.13
      box(0xe4d6b4,-18,.27,z,.7,.55,.9)
      place(new T.ConeGeometry(.77,.51,4),[0xae3631,cream,0xcc8541][j%3],-18,.79,z,1,1,1).rotation.y=.785
    }
  }
  if([0,1,2,4].includes(shot)||shot>=18)return
  for(let i=0;i<26;i++){
    const x=i*1.13-15,z=-13.7-random()*1.5
    box(0xfcebc7,x,.24,z,.87,.46,.67)
    const paint=[0xd94429,0xd6a644,0x258592,cream][i%4]
    place(new T.ConeGeometry(.76,.5,4),paint,x,.72,z,1,1,1).rotation.y=.785
    box(0x3c3240,x,.22,z+.35,.24,.4,.014)
  }
  for(let i=0;i<70;i++){
    const x=-14+i*.4
    beam(steel,V(x,1.2+.13*Math.sin(x),-12),V(x+.4,1.2+.13*Math.sin(x+.4),-12),.008)
    place(new T.ConeGeometry(.09,.21,3),[red,cream,0xfabc34,0x168edb][i%4],x,1.1+.13*Math.sin(x),-12,1,1,1).rotation.z=Math.PI
  }
}
function dirt(){
  for(let i=0;i<30;i++){
    const z=i*.44-7
    ball(0x996249,.56*Math.sin(z*.7),-.45,z,1.26+random()*.33,.48,.77)
  }
}
function extra(id){
  if(id===0){
    view([.25,8.08,6.7],[0,8.51,0],47)
    actor('owner',0,6.72,0,'smirk',{R:'hip'},.94)
    const iron=0x382c30
    for(let z of [-.52,.52]){
      box(iron,0,6.65,z,23,.13,.12)
      box(0xb8a997,0,6.722,z,23,.022,.11)
      box(0x663e2c,0,6.29,z,23,.08,.09)
      for(let i=-26;i<26;i++){
        const x=i*.4
        beam(iron,V(x,6.64,z),V(x+.4,6.28,z),.053)
        beam(iron,V(x,6.28,z),V(x+.4,6.64,z),.039)
        if(z>0)ball(material(0xffb657,false),x,6.56,z+.047,.034,.034,.034)
      }
      for(let i=-4;i<5;i++){
        const x=.91+2.4*i
        box(iron,x,3.14,z,.17,6.29,.17)
        for(let h=1;h<=6;h++){
          beam(iron,V(x,h-.92,z),V(x+2.4,h+.2,z),.065)
          beam(iron,V(x+2.4,h-.92,z),V(x,h+.2,z),.06)
        }
      }
    }
    for(let i=-30;i<31;i++)box(0x755344,i*.33,6.58,0,.17,.09,1.32)
    for(let i=0;i<24;i++){
      const x=-8+i*.7
      beam(steel,V(x,2+.06*x*x,-5),V(x+.7,2+.06*(x+.7)**2,-5),.12)
      box(iron,x,1+.03*x*x,-5,.09,2+.06*x*x,.09)
    }
  }else if(id===1){
    loop(-4.6,1,-1,4.88,4.82,steel,true)
    for(let x of [-4,-2.3])for(let z of [-1,.6]){
      box(0xcca574,x,4,z,.1,8,.1)
      for(let i=0;i<5;i++){
        beam(0xe2c494,V(-4,i*1.5,z),V(-2.3,(i+1)*1.5,z),.065)
        beam(0xd8bc94,V(-2.3,i*1.5,z),V(-4,(i+1)*1.5,z),.065)
      }
    }
    box(0xbb976e,-3.15,7.46,0,2,.12,1.7)
    actor('owner',-2.83,7.52,0,'grin',{R:'wave'},.64)
    beam(0xba8131,V(-2.3,8,.6),V(-.56,10.94,.6),.075)
    beam(steel,V(-.56,10.94,.6),V(-.56,6.2,.6),.024)
    moving('hook',[-4.6,5.82,-1],()=>cart(-.36,5.82,-1,false))
    view([4.45,8.67,9.48],[-1.17,6.16,0],50)
  }else if(id<12){
    dirt()
    for(let i=-38;i<=38;i++){
      const x=i*.23,y=.76+.038*x*x
      for(let z of [-1.44,-.48]){
        beam(steel,V(x,y,z),V(x+.23,.76+.038*(x+.23)**2,z),.09)
        ball(material([0xff3839,0x239aff,0x64fa89][(i+39)%3],false),x,y,z,.036,.036,.036)
      }
      box(steel,x,y-.07,-.96,.064,.09,1.19)
      if(i%6===0)box(steel,x,y*.5,-1,.07,y,.07)
    }
    light(0,.89,.41)
    actor('owner',id===11?-.94:0,.81,-.86,id===8?'angry':'think',{R:'hold',L:'hip'},.78)
    if(id<10)moving('hammer',[.31,1.84,-.51],()=>{
      box(0xecac54,.31,2.28,-.51,.064,.97,.063)
      box(steel,.31,2.73,-.51,.42,.234,.2)
    })
    if(id===11)actor('rival',.69,.02,.72,'plot',{R:'hip',L:'hold'},.78)
    if(id===8)view([1,1.37,5],[0,1.92,-.8],46)
    if(id===9)view([-2,1.96,8],[0,2.17,-1],46)
    if(id===10)view([.2,2.37,2.6],[0,1.9,-1],45)
    if(id===11)view([-.28,1.62,5.56],[0,1.61,0],42)
  }else if(id===21||id===22){
    const pt=(t,d)=>V((7+d)*Math.sin(t),.059,(7+d)*Math.cos(t)-7)
    for(let i=-65;i<65;i++){
      let t=i*.028
      beam(0x434556,pt(t,0),pt(t+.03,0),3.4).scale.y=.077
      for(let d of [-1.48,0,1.48])beam(d===0?0xffd145:cream,pt(t,d),pt(t+.03,d),.035).position.y=.116
      if(i%3===0)box(steel,...pt(t,1.82),.06,1.08,.06)
      beam(0xcdd7de,pt(t,1.82).add(V(0,.37,0)),pt(t+.03,1.82).add(V(0,.37,0)),.11)
    }
    if(id===21){box(steel,-2.4,.94,1.24,.065,1.8,.06)
    sign('↶',-2.4,1.85,1.24,.61,.6,'#f5c84c','#372523')
    sign('5 MPH',-2.4,1.34,1.24,.58,.26,'#f5c84c','#31251a')}
    const col=id===21?0x36c9ca:0xb02a23
    moving('car',[0,0,-7],()=>{
      box(col,0,.56,0,2.55,.52,1.1)
      box(0x273847,0,.98,0,1.32,.44,1)
      for(const s of [-1,1]){box(0x22202c,1.294*s,.56,0,.024,.19,.61);box(cream,s*.35,.99,-.514,.074,.39,.03);for(let j=0;j<8;j++)box(0xb5b4a2,1.31*s,.56,-.25+j*.07,.02,.15,.017)}
      box(cream,0,1.21,0,1.46,.083,1.1)
      for(let s of [-1,1]){
        box(cream,s*1.29,.42,0,.09,.09,1.2)
        box(col,s*.47,.98,.51,.06,.45,.06)
        for(let d of [-1,1]){
          ball(steel,s*.8,.38,d*.52,.285,.285,.14)
          ball(cream,s*.8,.38,d*.64,.145,.145,.04)
          ball(0xffea92,s*1.27,.67,d*.36,.045,.098,.098)
        }
      }
    })
    if(id===21)view([-3.47,.59,8.82],[-.41,.89,0],45)
    else view([-4.93,1.96,.97],[0,.52,0],53)
  }else if(id===31){
    view([.36,1.6,4.8],[0,2.18,0],44)
    actor('owner',-.47,.01,.42,'smirk',{look:1,headTilt:-9},.84)
    cart(-.58,.67,.89,false)
    moving('burst',[0,0,-11],()=>{
      for(let i=0;i<80;i++){
        const t=random(),r=.18+t*.88
        ball(material(t<.55?0xffbd60:[0xff722a,0x98493d,0x533942,0x413641][i%4],false),.7+(random()-.5)*t*3,.4+6*t,-11+random()*1.4,r,r*1.24,r)
      }
    })
  }else{
    loop(0,.58,0,2.26,4.6,steel)
    for(let s of [-1,1])beam(steel,V(2.23*s,8,0),V(5*s,0,1),.022)
    moving('ride',[0,5.18,0],()=>{cart(0,1.24,0,false);actor('owner',0,1.03,.14,'ride',{R:'up',L:'wave'},.75)})
    if(id===18||id===19||id===20){
      view([16,id===20?10:12.2,id===20?2.9:5.6],[0,id===18?7.2:4.16,0],id===18?52:id===20?42:46)
      if(id===18){
        view([16,12.2,5.6],[0,9.86,0],52)
        moving('nose',[16,12.2,5.6],()=>{
          const front=(dx,y,dz,w,h,depth,color)=>{
            const o=box(color,16+dx*.944-dz*.33,12.2+y,5.6+dx*.33+dz*.944,w,h,depth)
            o.rotation.y=-.337
          }
          front(-2.94,-1.62,0,.13,.88,2.08,0x84221b)
          front(-2.94,-1.17,0,.15,.04,2.12,0xd3b98e)
          front(-2.48,-1.58,0,1.08,.09,2.04,0x431921)
          for(let s of [-1,1]){
            front(-2.43,-1.56,s*.98,1.12,.82,.12,0x6a181a)
            front(-2.43,-1.14,s*.98,1.12,.04,.14,0xe4ca97)
          }
        })
      }else{
        const path=(t,d)=>V(-2.35-13*t,.58+3.9*Math.sin(t*Math.PI)**2,1.01+d+4.5*t*t)
        for(let i=0;i<50;i++){
          for(let d of [-.47,.47])beam(steel,path(i/50,d),path((i+1)/50,d),.088)
          beam(steel,path(i/50,-.58),path(i/50,.58),.068)
          if(i%5===0)beam(steel,path(i/50,0),path(i/50,0).setY(0),.12)
        }
      }
    }
    if(id===26)view([5.91,4.7,5.6],[.72,2.16,0],49)
    if(id===27)view([3.6,5.6,6],[.52,7.32,0],51)
    if(id===29)view([4.2,4.12,5.3],[.5,6.24,0],56)
    if(id===30)view([27,3.8,1],[0,5.88,0],49)
  }
}

function pack(technical){
  const groups={},images={}
  let seq=0
  const save=(c,w)=>{
    const d=document.createElement('canvas')
    d.width=w;d.height=Math.round(w*c.height/c.width)
    d.getContext('2d').drawImage(c,0,0,d.width,d.height)
    const tag='t'+seq++
    images[tag]=d.toDataURL().split(',')[1]
    return tag
  }
  for(const m of scene.children){
    if(!m.isMesh)continue
    const mat=m.material,g=m.geometry
    const cast=m.userData.cast
    const key=g.id+'_'+(mat.map?mat.id:'solid')+'_'+(m.userData.motion?.name||'')
    if(!groups[key]){
      let frames=[]
      if(mat.map){
        if(cast) frames=castFrames(cast).map(c=>save(c,384))
        else frames.push(save(mat.map.image,512))
      }
      groups[key]={p:Array.from(g.attributes.position.array),n:Array.from(g.attributes.normal.array),u:Array.from(g.attributes.uv.array),idx:g.index?Array.from(g.index.array):null,frames,cast,motion:m.userData.motion,items:[]}
    }
    m.updateMatrix()
    groups[key].items.push([...m.matrix.elements,...mat.color.clone().convertLinearToSRGB().toArray(),mat.isMeshBasicMaterial?1:0,mat.opacity])
  }
  camera.updateMatrixWorld()
  const result={technical,night,groups:Object.values(groups),images,sky:save(scene.background.image,540),cam:camera.matrixWorld.elements,fov:camera.fov}
  scene.traverse(o=>{
    if(o.geometry && ![cube,sphere].includes(o.geometry))o.geometry.dispose()
    if(o.material?.map){o.material.map.dispose();o.material.dispose()}
  })
  scene.background.dispose()
  return JSON.stringify(result)
}

export function castFrames({role,pose,expr}){
  const alt=role==='rival'?expr:expr==='nervous'?'shock':expr==='smile'?'grin':expr
  const frames=[{expr},{expr,blink:true},{expr:alt,headTilt:4,look:.42},
          {expr,headTilt:-4,L:role==='owner'?'hold':'wave'}]
  if(pose.travel){
    const step=pose.travel.gait==='run'?63:38
    for(const stride of [step,0,-step,0]){
      frames.push({expr,stride,L:stride>0?'point':'hip',R:stride<0?'point':'hip'})
    }
  }
  return frames.map(v=>portrait(role,{...pose,...v}))
}
