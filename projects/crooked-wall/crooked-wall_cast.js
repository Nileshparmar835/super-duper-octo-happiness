// New cast for this episode, drawn with the kit's ink linework.
export const outfits = {}
export function portrait(role,pose){ const c=sheet(); rick(c.g,outfits[role],{weight:.85,...pose}); return c.c }
function sheet(){const c=document.createElement('canvas');c.width=800;c.height=1600;const g=c.getContext('2d');g.translate(400,1550);g.scale(2,2);return{c,g}}
export const EXTRAS={
  otto:{o:{outfit:'trench',top:'#2f7d5b',hairStyle:'bald',pants:'#4a3a2c'},hat:'beanie',beard:true},
  reg:{o:{outfit:'suit',top:'#7a3f9e',tie:'#f1c24a',pants:'#2c2238',hairStyle:'hair',hair:'#3a2418',moustache:'#3a2418'},hat:'top',fur:true},
  v1:{o:{outfit:'trench',top:'#c8443c',hairStyle:'long',hair:'#c48b49',pants:'#33405a'},scarf:'#f4d35e'},
  v2:{o:{outfit:'suit',top:'#2f6f9e',tie:'#2f6f9e',hairStyle:'curly',hair:'#2b211c'},scarf:'#e8546c'},
  v3:{o:{outfit:'trench',top:'#e08a2e',hairStyle:'bun',hair:'#8f4a26',pants:'#3b3b46'},scarf:'#3fae9c'},
  crew:{o:{outfit:'suit',top:'#f2b521',tie:'#5a4630',pants:'#46566a'},hat:'hard'},
}
function path(g,d,fill){const p=new Path2D(d);g.fillStyle=fill;g.fill(p);g.stroke(p)}
function dress(g,x){
  g.save();g.strokeStyle='#261b22';g.lineWidth=11;g.lineJoin='round'
  if(x.fur) path(g,'M-80 -462 C-110 -420 -50 -400 0 -428 C50 -400 110 -420 80 -462 C40 -440 -40 -440 -80 -462Z','#f6f0e4')
  if(x.scarf){path(g,'M-62 -468 C-30 -440 30 -440 62 -468 L66 -440 C30 -414 -30 -414 -66 -440Z',x.scarf);path(g,'M24 -430 L62 -432 L70 -340 L34 -336Z',x.scarf)}
  g.translate(0,-542)
  if(x.beard) path(g,'M-86 26 C-104 112 -50 178 0 180 C50 178 104 112 86 26 C60 62 30 44 0 58 C-30 44 -60 62 -86 26Z','#c9c6c0')
  if(x.hat==='beanie'){path(g,'M-102 -44 C-112 -164 112 -164 102 -44 Z','#2f6f9e');path(g,'M-108 -64 L108 -64 L106 -34 L-106 -34Z','#24557a');g.beginPath();g.arc(0,-150,27,0,7);g.fillStyle='#f6f0e4';g.fill();g.stroke()}
  if(x.hat==='top'){path(g,'M-66 -80 L-74 -208 C-30 -222 30 -222 74 -208 L66 -80Z','#2c2238');path(g,'M-68 -112 L68 -112 L66 -82 L-66 -82Z','#f1c24a');path(g,'M-122 -78 C-80 -98 80 -98 122 -78 C80 -58 -80 -58 -122 -78Z','#2c2238')}
  if(x.hat==='hard'){path(g,'M-100 -48 C-100 -158 100 -158 100 -48Z','#f58a1f');path(g,'M-128 -46 C-70 -66 70 -66 128 -46 L122 -34 C60 -50 -60 -50 -122 -34Z','#f58a1f')}
  g.restore()
}
export function draw(spec,portraitFn,rick){
  const {role,...pose}=spec,c=sheet(),x=EXTRAS[role]
  rick(c.g,x.o,{weight:.9,...pose});dress(c.g,x)
  return c.c
}
