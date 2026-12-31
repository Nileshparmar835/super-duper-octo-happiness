export const outfits = {}
export function portrait(role,pose){
  const c=document.createElement('canvas')
  c.width=800;c.height=1600
  const g=c.getContext('2d')
  g.translate(400,1550);g.scale(2,2)
  if(role==='owner'||role==='rival') parkLead(g,role,pose)
  else rick(g,outfits[role],{weight:.82,...pose})
  return c
}
// Supporting cast for the auction world. The two leads come unchanged from characters/park_leads.js.
export const EXTRAS = {
  auctioneer:{o:{outfit:'suit',top:'#6d1f2c',tie:'#f6c755',pants:'#2b1f2c',hairStyle:'hair',hair:'#b9b4ac',moustache:'#c9c4bb'}},
  collector:{o:{outfit:'suit',top:'#1f4a45',tie:'#b23a48',hairStyle:'curly',hair:'#e8e4da',glasses:'round',moustache:'#e8e4da'}},
  a1:{o:{outfit:'suit',top:'#26365f',tie:'#c0392b',hat:'tophat'}},
  a2:{o:{outfit:'dress',top:'#8c2752',hairStyle:'bun',hair:'#2b211c'}},
  a3:{o:{outfit:'suit',top:'#454049',tie:'#4379ce',hairStyle:'curly',hair:'#3a2620'}},
  a4:{o:{outfit:'dress',top:'#1f7a6d',hairStyle:'long',hair:'#c48b49'}},
  a5:{o:{outfit:'suit',top:'#6a4a2e',tie:'#f1d27a',hat:'bowler',glasses:'round'}},
  a6:{o:{outfit:'dress',top:'#5a3f9e',hairStyle:'pigtails',hair:'#8f4a26'}},
}
// Back of a seated guest, same ink weight, for shots that look past the crowd at the stage.
function back(g,o){
  const ink='#261b22'
  g.lineWidth=11;g.strokeStyle=ink;g.lineJoin='round'
  const body=new Path2D('M-64 -210 C-86 -160 -84 -60 -74 0 L74 0 C84 -60 86 -160 64 -210 C40 -240 -40 -240 -64 -210Z')
  g.fillStyle=o.top||'#2b2f3d';g.fill(body);g.stroke(body)
  g.beginPath();g.ellipse(0,-305,100,94,0,0,7);g.fillStyle='#efe9ee';g.fill();g.stroke()
  const h=new Path2D('M-102 -300 C-108 -430 108 -430 102 -300 C96 -240 60 -222 0 -238 C-60 -222 -96 -240 -102 -300Z')
  g.fillStyle=o.hair||(o.hat?'#2a2428':'#4a3226');g.fill(h);g.stroke(h)
}
export function draw(spec,portrait,rick){
  if(spec.role==='owner'||spec.role==='rival'){
    const {role,...pose}=spec
    return portrait(role,pose)
  }
  const c=document.createElement('canvas');c.width=800;c.height=1600
  const g=c.getContext('2d');g.translate(400,1550);g.scale(2,2)
  const {role,back:isBack,...pose}=spec
  if(isBack||pose.pose==='sit')g.translate(0,-170)
  if(isBack)back(g,EXTRAS[role].o)
  else rick(g,EXTRAS[role].o,{weight:.85,...pose})
  return c
}
