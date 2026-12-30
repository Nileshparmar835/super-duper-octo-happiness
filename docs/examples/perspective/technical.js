// Position the front faces at z=0 and z=-6. The camera starts at z=6.
export default function build({id,T,scene,box,ball,sign,place}){
  const c=document.createElement('canvas')
  c.width=540;c.height=960
  const g=c.getContext('2d'), sky=g.createLinearGradient(0,0,0,960)
  sky.addColorStop(0,'#2356a1');sky.addColorStop(1,'#bafaff')
  g.fillStyle=sky;g.fillRect(0,0,540,960)
  scene.background=new T.CanvasTexture(c)
  const navy=0x152947, mint=0x66ead9, cream=0xfff5cd
  box(navy,0,-.12,-3,32,.24,32)
  for(let i=-12;i<=12;i++){
    box(0x56759a,i,0,-3,.018,.012,26)
    box(0x56759a,0,0,i-3,26,.012,.018)
  }
  for(let i=-10;i<=10;i++){
    box(0x244167,i*1.36,3.5,-12,1.32,7,.26)
    box(mint,i*1.36+.62,3.6,-11.85,.03,6.8,.04)
    for(const y of [1,5.7])box(0x497092,i*1.36,y,-11.81,1.22,.04,.08)
  }
  // A tilting split-flap wall opens on the depth test. Its stripes give the
  // audience a stationary horizon once the camera starts to move.
  if([0,3,4,6].includes(id)){
    for(let j=-9;j<=10;j++){
      const y=2+j*.59, z=(id===0||id===4)?-7:-1
      const flap=box(j%2?0x5284ac:0x234875,0,y,z,19,.565,.06)
      flap.userData.motion={name:'spin:flap'+j,pivot:[0,y,z],axes:[1,2],rate:1.12,origin:[0,0,0,11.65,2,0,10.3][id]+j*.06}
    }
  }
  if(id===2||id===5){
    // Twin runners trace the measured distance without covering any number.
    for(let x of [-.37,1.09]){
      const marker=box(0xfff4ae,x,.11,-.02,.18,.12,.68)
      marker.userData.motion={name:'slide:meter',pivot:[0,0,0],delta:[0,0,-5.95]}
    }
    for(let i=1;i<=6;i++){
      box(i%2?0xffcc39:0xff9d24,.36,.025,.5-i,1.15,.03,.92)
      const tile=sign(String(i),.36,.055,.5-i,1,.74,'#643721','#ffffff')
      const ink=tile.material.map.image.getContext('2d')
      ink.fillStyle='#643721';ink.fillRect(0,0,1024,256)
      ink.fillStyle='#ffffff';ink.font='196px Lilita'
      ink.scale(3.2,1);ink.fillText(String(i),160,199)
      tile.rotation.x=-Math.PI/2
    }
  }
  const measure=(id===3||id===6)
  for(const [x,z,w,col,key] of [[-.72,0,1,0xff5f3d,'A'],[measure?1.05:1.44,measure?0:-6,2,0x09b6cb,'B']]){
    box(navy,x,1,z-.16,.12,2,.12)
    box(0x71819a,x,.06,z-.16,.73,.12,.64)
    box(col,x,2,z-.075,w,w,.15)
    for(const side of [-1,1]){
      box(cream,x,2+side*w*.455,z,.91*w,.018*w,.01)
      box(cream,x+side*w*.455,2,z,.018*w,.91*w,.01)
      for(const dy of [-1,1])ball(navy,x+side*w*.39,2+dy*w*.39,z,.028*w,.028*w,.018*w)
    }
    const label=sign(key,x,2,z+.009,w*.55,w*.48,key==='A'?'#b93024':'#065b72','#ffffff')
    const canvas=label.material.map.image, ink=canvas.getContext('2d')
    ink.fillStyle=key==='A'?'#b93024':'#065b72'
    ink.fillRect(0,0,1024,256)
    ink.fillStyle='#ffffff';ink.font='192px Lilita'
    ink.scale(3.4,1);ink.fillText(key,512/3.4,197)
    if(measure){
      const y=2+w*.5+.14
      box(cream,x,y,z,w,.035,.04)
      for(let i=0;i<=w*4;i++)box(cream,x-w/2+i*.25,y,z,.021,i%4?.1:.2,.04)
      sign(w+' m',x,y+.26,z,.78,.28,'#122042','#ffffff')
    }
  }
  const [eye,eyeEnd,target,targetEnd,fov]=[
    [[0,1.34,6],[0,2,6],[0,1.34,0],[0,2,0],45],
    [[0,2,6],[5,6,7],[0,2,-3],[.13,1.6,-3],61],
    [[7,10,6],[9,15,5],[.33,1.6,-3],[.53,1.6,-3],57],
    [[.4,2,12.5],[.4,2,7.5],[.4,2,0],[.4,2,0],49],
    [[-.89,2,2.6],[-.48,2,3],[-.72,2,0],[-.72,2,0],47],
    [[.45,7.9,-2.6],[1.2,11,-2.5],[.36,0,-3.75],[.36,0,-2.45],51],
    [[1.05,3.22,5.3],[1.05,2.02,6.7],[1.05,3.22,0],[1.05,2.02,0],47]
  ][id]
  return {scene:id,eye,eyeEnd,target,targetEnd,fov}
}
