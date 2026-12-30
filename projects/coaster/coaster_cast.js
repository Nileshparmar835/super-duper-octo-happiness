export const outfits = {
  owner:{hat:'rideCap',outfit:'denim',top:'#ffbd2d',pants:'#688fcc'},
  rival:{hat:'sweep',outfit:'suit',top:'#fff0d1',tie:'#39251f'},
  guest:{hair:'#442c26',outfit:'tee',top:'#233c6b'},
  kid:{hair:'#8f4a26',outfit:'dress',top:'#c32846'},
  visitor:{hair:'#c48b49',outfit:'tee',top:'#3ba581'},
  fan:{hat:'cap',hatCol:'#4379ce',outfit:'tee',top:'#e09628'}
}
export function portrait(role,pose){
  const c=document.createElement('canvas')
  c.width=800;c.height=1600
  const g=c.getContext('2d')
  g.translate(400,1550);g.scale(2,2)
  if(role==='owner'||role==='rival') parkLead(g,role,pose)
  else rick(g,outfits[role],{weight:.82,...pose})
  return c
}
