// New cast for this episode, drawn with the kit's ink linework.
export const outfits = {}
export function portrait(role,pose){ const c=sheet(); rick(c.g,outfits[role],{weight:.85,...pose}); return c.c }
function sheet(){const c=document.createElement('canvas');c.width=800;c.height=1600;const g=c.getContext('2d');g.translate(400,1550);g.scale(2,2);return{c,g}}
export const EXTRAS={
  pearl:{o:{outfit:'trench',top:'#f7c52b',hairStyle:'bun',hair:'#f4f1ea',glasses:'round',pants:'#3a5f8a'},hat:'souwester'},
  baxter:{o:{outfit:'suit',top:'#e8546c',tie:'#2bb3a8',pants:'#f1ead8',hairStyle:'hair',hair:'#241a18',moustache:'#241a18'},hat:'boater'},
}
function path(g,d,fill){const p=new Path2D(d);g.fillStyle=fill;g.fill(p);g.stroke(p)}
function hat(g,kind){
  // head centre sits at y=-542 in kit units
  g.save();g.translate(0,-542);g.strokeStyle='#261b22';g.lineWidth=11;g.lineJoin='round'
  if(kind==='souwester'){
    path(g,'M-86 -56 C-84 -150 84 -150 86 -56 Z','#f7c52b')
    path(g,'M-138 -38 C-110 -74 110 -74 138 -38 C120 -16 90 -46 0 -52 C-90 -46 -120 -16 -138 -38Z','#e5ad14')
    g.lineWidth=7;path(g,'M-84 -70 C-30 -84 30 -84 84 -70 L84 -58 C30 -70 -30 -70 -84 -58Z','#c9353f')
  }else{
    path(g,'M-78 -76 L-74 -142 C-40 -154 40 -154 74 -142 L78 -76 Z','#f2d58a')
    path(g,'M-77 -104 L77 -104 L78 -78 L-78 -78Z','#2bb3a8')
    path(g,'M-134 -76 C-90 -94 90 -94 134 -76 C90 -56 -90 -56 -134 -76Z','#f2d58a')
  }
  g.restore()
}
export function draw(spec,portraitFn,rick){
  const {role,...pose}=spec,c=sheet()
  rick(c.g,EXTRAS[role].o,{weight:.9,...pose});hat(c.g,EXTRAS[role].hat)
  return c.c
}
