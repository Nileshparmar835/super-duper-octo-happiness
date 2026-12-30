import {still} from './scene.js'
const font=new FontFace('Lilita','url(../../tools/fonts/LilitaOne.ttf)')
document.fonts.add(await font.load())
const ref=new Image()
ref.src='../../reference/ricks-study/coaster_sheet.jpg'
await ref.decode()
const c=document.querySelector('#sheet'),g=c.getContext('2d')
c.width=1224;c.height=2990
g.fillStyle='#101720';g.fillRect(0,0,c.width,c.height)
function label(str,x,y,size,col='#f8f6ed'){
  g.fillStyle=col;g.font='bold '+size+'px sans-serif';g.fillText(str,x,y)
}
label('THIS SHAPE SAVED ROLLER COASTERS',40,62,34)
label('02   /   VISUAL TEST',926,59,23,'#9ed7ff')
const shots=[[2,'down,'],[4,'for'],[6,'a soda can.'],[12,'is tall'],[13,'the first cart'],[14,'morning,'],[15,'perfect'],[17,'into his,'],[24,'circle'],[28,'is']]
for(const [i,[id,caption]] of shots.entries()){
  const x=40+i%2*586,y=142+Math.floor(i/2)*570
  label(String(i+1).padStart(2,'0')+'    GENERATED',x,y-16,22,'#79e0cd')
  label('REFERENCE',x+278,y-16,22,'#b3bed0')
  g.drawImage(still(id),x,y,270,480)
  g.drawImage(ref,id%8*270,Math.floor(id/8)*480,270,480,x+278,y,270,480)
  g.save()
  g.textAlign='center';g.font='22px Lilita';g.lineJoin='round';g.lineWidth=4.6
  g.strokeStyle='#151117';g.fillStyle='white'
  g.strokeText(caption,x+135,y+345)
  g.fillText(caption,x+135,y+345)
  g.restore()
}
window.ready=true
