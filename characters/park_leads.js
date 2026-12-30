// Draw the two leads in the same foot-relative coordinates as rick.js.
// Outlines, quadratic curves and ellipses use the kit's brush primitives.
export function parkLead(g,role,pose={}){
  const rival=role==='rival', ink='#261b22', gold='#f6c755'
  const draw=(path,fill,w=5,color=ink)=>{
    const p=new Path2D(path)
    if(fill){g.fillStyle=fill;g.fill(p)}
    if(w){g.strokeStyle=color;g.lineWidth=w;g.stroke(p)}
  }
  const stroke=(d,w=5,c=ink)=>draw(d,null,w,c)
  const fade=(l,m,r)=>{
    const grad=g.createLinearGradient(-89,0,88,0)
    grad.addColorStop(0,l);grad.addColorStop(.42,m);grad.addColorStop(1,r)
    return grad
  }
  g.lineJoin='round';g.lineCap='round'
  for(const s of [-1,1]){
    const dx=s*(rival?22:31)
    line(g,[[dx,-280],[dx+s*2,-4],[dx+s*(rival?2:32),-4]],rival?10:11,ink)
  }
  g.save();g.translate(0,rival?-244:-257)
  if(rival){
    draw('M-41 -212 Q-62 -180 -55 -48 Q-51 -4 -17 -3 L18 -3 Q56 -4 53 -48 Q59 -184 34 -212Z',fade('#f7dbac','#fff5da','#d0b793'),8)
    draw('M-38 -204 L-22 -80 L13 -201Z','#291e25')
    stroke('M-49 -193 L-19 -77 L35 -193 M-17 -77 L-30 -5 M-17 -77 L-5 -5',3)
    stroke('M4 -109 l22 4',3)
    for(let i=0;i<3;i++)ell(g,-17,-68+i*20,4,4,gold,2)
  }else{
    const bib='M-55 -210 C-78 -190 -91 -87 -79 -38 Q-73 -3 -41 -3 L42 -3 Q85 -4 80 -66 C79 -122 75 -183 47 -210Z'
    draw(bib,fade('#ffcb46','#f3b724','#b97918'),8)
    g.save();g.clip(new Path2D(bib))
    const den=fade('#92acc9','#7898bf','#41699d')
    draw('M-95 -80 L-60 -80 L-46 -152 L-45 -207 L-29 -207 L-31 -155 L18 -155 L18 -207 L32 -207 L36 -151 L48 -80 L94 -80 L94 8 L-91 8 Z',den,4)
    stroke('M-85 -80 H87 M-52 -78 L-52 -26 M49 -79 L49 -36',2,'#385780')
    for(let s of [-42,26])ell(g,s,-151,7,7,gold,3)
    for(let s of [-77,77])ell(g,s,-75,5,5,gold,2)
    g.setLineDash([4,4]);stroke('M-45 -89 L-42 -143 L-1 -143 L-1 -89 Z',1.4,'#e2c590')
    g.setLineDash([])
    g.save();g.translate(16,-114);g.rotate(-.065)
    draw('M-10 -16 H10 V16 H-10Z','#b72626',3)
    for(let j=-12;j<=12;j+=8){
      for(let s of [-1,1])stroke('M'+s*8+' '+(j-3)+' l'+s*7+' 6',3,'#fff0c0')
      stroke('M-9 '+j+' H9',2,'#ef9274')
    }
    g.restore();g.restore()
  }
  for(let s of [-1,1]){
    const arm=s<0?pose.L:pose.R
    g.save();g.scale(s,1)
    const sx=rival?35:51
    let end=[105,-36],route='Q93 -91 105 -36'
    if(arm==='hip'){end=[rival?44:94,rival?-69:-74];route=(rival?'C128 -138 122 -135 ':'C140 -153 153 -154 ' )+end.join(' ')}
    if(arm==='hold'){end=[23,-87];route='Q124 -74 23 -87'}
    if(arm==='wave'||arm==='up'){end=[124,-268];route='Q144 -180 124 -268'}
    if(arm==='point'){end=[105,-103];route='Q42 -90 105 -103'}
    stroke('M'+sx+' -174 '+route,10)
    ell(g,...end,10,12,ink,0);g.restore()
  }
  g.restore()
  g.save();g.translate(rival?-1:0,rival?-537:-548);g.rotate((pose.headTilt||0)*Math.PI/180)
  const head='M-99 -5 C-103 -59 -53 -98 -5 -96 C62 -96 105 -58 99 -1 C92 55 53 94 -2 94 C-56 94 -95 50 -99 -5Z'
  g.save();g.translate(5,4);draw(head,ink,9);g.restore();draw(head,ink,7)
  const soft=g.createRadialGradient(-32,-29,36,-22,-18,124)
  soft.addColorStop(0,'#fffcfb');soft.addColorStop(.66,'#fdf7f5');soft.addColorStop(1,'#d2c2d3')
  draw(head,soft,3)
  stroke('M-64 71 Q-14 112 46 83 Q94 60 101 2',8)
  if(!rival){
    draw('M-94 -25 Q-94 -84 -37 -87 H47 Q100 -86 96 -18 L61 -57 Q-14 -94 -70 -55Z','#744333',5)
    const cap='M-96 -68 Q-65 -123 -5 -123 Q61 -121 90 -65 Q-12 -85 -96 -68Z'
    draw(cap,fade('#ad2633','#f64a45','#b71933'),6)
    stroke('M-7 -122 L-9 -73',3,'#8b2230')
    stroke('M-9 -117 Q46 -112 79 -71',3,'#ff9d86')
    g.setLineDash([3,4]);stroke('M-5 -115 L-5 -79 M-83 -70 Q-27 -88 74 -71',2,'#da7c6a');g.setLineDash([])
    draw('M-104 -63 Q-18 -87 82 -63 Q65 -56 45 -60 Q-34 -66 -104 -63Z','#aa2434',4)
    ell(g,-6,-122,5,3,'#dd493e',3)
  }else{
    draw('M-89 -46 Q-100 -76 -82 -83 Q-46 -106 30 -98 Q90 -95 72 -73 Q117 -40 95 30 L80 -6 Q58 -44 25 -44 L0 -47 L-24 -38 L-41 -47 Q-69 -56 -89 -46Z',fade('#745338','#422c24','#221720'),7)
    for(let x=-82;x<51;x+=12)stroke('M'+x+' -55 q-12 -24 12 -36',2,'#583e33')
    stroke('M-75 -83 Q-43 -104 50 -91',5,'#82604b')
  }
  const ex=pose.expr,delta=(pose.look||0)*7
  g.translate(delta-(rival?10:6),rival?-2:-1)
  const sly=['plot','challenge','angry','stern','smirk','sly'].includes(ex)
  const tired=['bored','think'].includes(ex)
  const alarm=['shock','nervous'].includes(ex)
  for(const s of [-1,1]){
    g.save();g.scale(s,1)
    if(rival&&sly)stroke('M6 -29 L30 -48',6)
    if(!sly)stroke(tired?'M10 -56 Q29 -51 45 -39':'M9 -47 Q22 -57 41 -48',6)
    if(pose.blink||ex==='beam'||ex==='ride')stroke('M14 3 Q27 -5 40 3',5)
    else if(alarm){
      ell(g,25,0,21,19,'#fffcfa',5)
      ell(g,24,1,5,6,ink,0)
    }else if(sly||tired){
      ell(g,25,3,8,9,ink,0)
      stroke(sly?'M9 1 L43 -9':'M9 -3 Q24 -7 43 -3',7)
    }else ell(g,26,0,8.6,12.5,ink,0)
    g.restore()
  }
  if(['grin','challenge','beam','ride'].includes(ex)){
    const d=rival?'M-37 33 Q-9 30 41 21 Q9 53 -37 33Z':'M-47 28 Q0 36 45 26 Q3 75 -47 28Z'
    draw(d,ink,5)
    g.save();g.clip(new Path2D(d))
    if(rival)g.rotate(-.12)
    for(let x=-34;x<34;x+=14)draw('M'+x+' '+(rival?29:34)+' h11 v6 q-6 3 -11 0Z','#fffdf1',0)
    g.restore()
  }else if(alarm)ell(g,0,34,10,7,ink,0)
  else if(tired)ell(g,1,34,12,3.6,ink,0,.32)
  else if(ex==='smirk')draw('M-18 26 Q0 33 19 20 Q10 57 -18 26Z',ink,3)
  else if(ex==='stern'||ex==='angry')stroke('M-15 38 Q1 23 15 37',5)
  else stroke('M-14 30 Q0 41 17 26',5)
  g.restore()
}
