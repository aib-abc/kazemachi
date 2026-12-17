// Shopfronts, balconies, blinds and reflections adapted from the previous 坂道来信 material atlas.
window.avenue=function(){
const T=THREE,canvasTex=Land.tex,PI=Math.PI;
let detailSeed=751210;
 const roll=()=>((detailSeed=Math.imul(detailSeed,1664525)+1013904223>>>0)/4294967296);
 const sample=a=>a[Math.floor(roll()*a.length)];
 const zinc=0x566978,ivory=0xf3eee2,aluminium=0xa4b2af;
 // Four elevation types, with four variations of each. One tile spans a whole storey,
 // so fine muntins and blinds disappear into the mipmaps at the skyline.
 const fronts=canvasTex(1024,1024,c=>{
  const fill=(color,x,y,w,h)=>{c.fillStyle=color;c.fillRect(x,y,w,h)};
  for(let id=0;id<32;id++){
   const theme=id>>2,glazed=theme===2||theme===5,bal=theme===1||theme===6;
   const plaster=['#efdecd','#ead7bb','#d2dbd9','#d6a08b','#ced0c9','#b6ccd1','#efe9dc','#b2a398'][theme];
   c.save();c.translate(id%4*256,Math.floor(id/4)*128);
   c.beginPath();c.rect(0,0,256,128);c.clip();
   fill(plaster,0,0,256,128);
   for(let i=0;i<28;i++)fill('rgba(49,57,70,.084)',0,4.7*i,256,.83);
   let shade=c.createLinearGradient(0,4,0,124);
   shade.addColorStop(0,'#21364b6c');shade.addColorStop(.17,'#21364b12');
   shade.addColorStop(.65,'#ffefcf08');shade.addColorStop(1,'#242e3e30');fill(shade,0,0,256,128);
   const n=theme===3||theme===6?2:3;
   const unit=(glazed?249:231)/n;
   for(let b=0;b<n;b++){
    const center=128+(b-(n-1)/2)*unit;
    const w=glazed?unit-1:bal?unit*.862:unit*.693;
    const x=center-w*.5,y=glazed?20:bal?17:31,h=glazed?80:bal?86:57;
    fill('#354152',x-2,y-3,w+4,h+5);
    let reflection=c.createLinearGradient(0,y,0,y+h);
    reflection.addColorStop(0,bal?'#243645':'#4c7384');
    reflection.addColorStop(.63,sample(['#849eae','#7ca7b5','#507c8f','#859699']));
    reflection.addColorStop(1,'#334458');fill(reflection,x,y,w,h);
    const panes=glazed?3:2;
    for(let j=0;j<panes;j++){
     const pitch=w/panes,xx=x+pitch*j;
     if(roll()<(glazed?.17:.42)){
      fill(sample(['#aababc','#d3cbc0','#a5a7a3','#e9e4d7','#87969a']),xx,y,pitch,h);
      for(let a=0;a<9;a++)fill('#36445940',xx,y+h*a/9,pitch,1.7)
     }else{
      if(roll()<.12)fill('#cffaff88',xx,y,pitch,h);
      for(let a=0;a<5;a++)fill('#1d314962',xx+pitch*a/5,y+h,pitch/5,-h*(.11+roll()*.31));
      c.fillStyle=roll()<.11?'#fffce08e':'#d0f8ff31';
      c.beginPath();c.moveTo(xx,y+h*.35);c.lineTo(xx+pitch,y+h*.11);
      c.lineTo(xx+pitch,y+h*.29);c.lineTo(xx,y+h*.53);c.fill()
     }
     fill('#273d50',xx-1.6,y,3,h);fill('#ced5d0',xx+.74,y,1.36,h)
    }
    fill('#10243855',x,y,w,10);
    if(glazed||theme===3){fill('#39475a',x,y+13,w,4);fill('#a7b8b9',x,y+13,w,1.5)}
    fill('#37425666',x-5,y+h+2,w+10,7);fill('#f4efe2',x-5,y+h+1,w+10,3);
    if(!glazed&&!bal&&roll()<.47){
      fill('#26344a52',x+w-19,95,31,23);fill('#dfdfd2',x+w-22,92,29,20);
      c.fillStyle='#77878a';c.beginPath();c.arc(x+w-11,102,8,0,2*PI);c.fill();
      for(let a=0;a<5;a++)fill('#d5d5c6',x+w-21,95+a*3,20,1.2)
    }
    if(bal){
      fill('#27384c60',x-1,69,w+2,39);
      for(let k=0;k<16;k++)fill('#bdc3c1',x+w*k/16,67,2.4,41);
      fill('#56616d',x-2,66,w+4,5);fill('#ebede3',x-2,65,w+4,2);
      if(roll()<.33)fill(sample(['#cedce0','#fff7e4','#d09c95']),x+7,65,22,37)
    }
   }
   if(!glazed){
    fill('#40556768',9,0,5,128);fill('#f1efdf',7,0,2,128);
    fill('#859391',7,43,4,3);fill('#859391',7,110,4,3)
   }
   fill('#3d506062',0,119,256,6);fill('#fffaefbd',0,117,256,3);
   c.restore()
  }
 });
 const elevation=new T.MeshLambertMaterial({map:fronts});elevation.userData.facade=true;
 const floors=Array.from({length:32},(_,j)=>{
   const q=new T.PlaneGeometry(1,1),uv=q.attributes.uv;
   for(let i=0;i<4;i++)uv.setXY(i,(j%4+.017+.966*uv.getX(i))/4,(7-(j>>2)+.032+.936*uv.getY(i))/8);
   return q
 });
 
elevation.userData.windows=1;
return {elevation,floors}
};