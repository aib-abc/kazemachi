// The four urban districts. North points along -Z.
(() => {
const T=THREE,pi=Math.PI,q=pi/2,clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const smooth=(a,b,v)=>{let t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t)};
function streets(id,k){
 const {root,box,ground,house,tube,tree,ball,sign,block,palette:p,random:r}=k;
 let tick=[],region={},beach;
 function lawn(c=p.asphalt,h=-.026){ground(0,h,0,310,310,c,8)}
 function wire(a,b,R=.014,sag=.62){
  let last=a;
  for(let i=1;i<=8;i++){let u=i/8,v=a.map((x,j)=>x+(b[j]-x)*u-(j===1?4*sag*u*(1-u):0));tube(last,v,R,0x29313b,4);last=v}
 }
 function poles(x,z,dx,dz,count,level=()=>0){
  let last;
  for(let i=0;i<count;i++){
   let X=x+i*dx,Z=z+i*dz,Y=level(X,Z);
   tube([X,Y,Z],[X,Y+8.3,Z],.146,0x90918c,9,.086);
   for(let y of [.5,.64,5.74,7.9])tube([X,Y+y,Z],[X,Y+y+.083,Z],.15,0x394453,8);
   box(X,Y+7.87,Z,dx?.089:1.8,.096,dx?1.8:.089,0x4d5960);
   tube([X+.31,Y+5.82,Z],[X+.31,Y+6.68,Z],.241,0x889397,9);
   box(X+.163,Y+6.03,Z,.44,.12,.11,0x414b55);
   for(let j of [-1,0,1]){
    let P=[X+(dx?0:j*.736),Y+8.06,Z+(dx?j*.736:0)];
    tube([P[0],Y+7.89,P[2]],P,.044,0xddd8c4,6);
    if(last)wire(P,[P[0]-dx,last+.014*j,P[2]-dz],.017,.42+j*.083)
   }
   last=Y+8.06;block(X,Z,.208,.208,Y,Y+8.3)
  }
 }
 function fence(x1,z1,x2,z2,y,h=1.08,col=0x668087){
  let dx=x2-x1,dz=z2-z1,n=Math.ceil(Math.hypot(dx,dz)/1.69);
  for(let i=0;i<=n;i++)box(x1+i*dx/n,y+h*.5,z1+i*dz/n,.058,h,.058,col);
  for(let v of [.15,.61,1])tube([x1,y+v*h,z1],[x2,y+v*h,z2],.033,col,6)
 }
 function street(x,z,w,d,y=0,lines=true){
  ground(x,y+.003,z,w,d,p.asphalt,6);
  let N=Math.max(w,d),short=Math.min(w,d);
  if(lines)for(let s of [-1,1]){
   let o=s*(short*.5-.7);
   box(x+(d>w?o:0),y+.012,z+(d>w?0:o),w>d?w:.08,.008,w>d?.08:d,0xe4dfcb)
  }
  if(short>6)for(let j=4;j<N;j+=6)box(x+(w>d?j-N/2:0),y+.014,z+(d>w?j-N/2:0),w>d?2.7:.1,.008,d>w?2.7:.1,0xe9dfc9)
 }
 function lamp(x,z,h=4.6){
   tube([x,0,z],[x,h,z],.073,0x374451,7,.049);box(x,h,z,.49,.091,.48,0x27383d);
   let m=new T.MeshLambertMaterial({color:0xffedbc,emissive:0xfbaf59});m.userData.washi=true;
   box(x,h-.196,z,.331,.348,.32,m);box(x,h-.39,z,.38,.05,.38,0x38404c)
 }
 function district(step,yfn,keep,style){
  for(let i=-4;i<=4;i++)for(let j=-4;j<=4;j++){
   let x=i*step,z=j*step;
   if(!keep(x,z))continue;
   let y=yfn(x,z),ry=(Math.abs(z)>Math.abs(x)?(z>0?pi:0):x>0?-q:q);
   let s=style(x,z),t=s>5?4+Math.floor(r()*7):r()<.17?1:2;
   let w=9+6*r(),d=8+4*r();
   if(s>=6){w+=3;d+=5}
   box(x,y-.066,z,step*.685,.129,step*.71,0xa1a096);
   house(x,y,z,w,d,t,ry,s);
   if(s<6)house(x+(ry===0||ry===pi?9:0),y,z+(ry===q||ry===-q?9:0),5.25,5.7,2,ry,s===4?4:Math.floor(r()*4));
   tree(x-9,y,z-8,4+r()*4,r()<.19?'pink':'green');
   if(r()<.64)tree(x+8,y,z-8,4+r()*3,r()<.23?'gold':'green')
  }
 }
 function tram(z,y,color,urban=false){
  let train=new T.Group();train.userData.live=true;root.add(train);
  const length=urban?15:11.2,N=urban?5:3;
  for(let car=0;car<N;car++){
   let ox=(car-(N-1)/2)*(length+.28);
   let B=(x,v,u,w,h,d,m)=>box(ox+x,v,u,w,h,d,m,0,0,0,train);
   B(0,1.883,0,length,2.75,2.635,urban?0xc0c7cb:0xf5e9be);
   B(0,3.299,0,length-.163,.264,2.72,0x6c7d84);B(0,3.535,0,3.62,.278,1.77,0x98a6a3);
   B(0,.493,0,length-.782,.496,2.11,0x253141);
   for(let s of [-1,1]){
    B(0,1.18,1.335*s,length,urban?.331:1.21,.059,color);
    B(0,2.328,1.326*s,length-.072,1.091,.049,0x495667);
    let n=urban?13:10;
    for(let j=0;j<n;j++){
     let X=(j-(n-1)/2)*(length-.38)/n,w=(length-.38)/n-.105;
     B(X,2.324,1.369*s,w,.898,.045,0x93c7d0);
     B(X,2.64,1.399*s,w,.061,.035,0xf4e7b5);
     if(j===1||j===n-2){B(X,1.18,1.371*s,w,.98,.046,0xb3bdad);B(X,1.698,1.416*s,.031,2.171,.044,0x455466)}
    }
    B(s*(length*.5+.011),2.36,0,.069,1.36,2.463,0x2d4350);
    for(let j of [-1,1]){
     B(s*(length*.5+.066),2.293,j*.642,.03,.795,.994,0x81a5b7);
     B(s*(length*.5+.042),1.303,j*.927,.097,.214,.219,0xffefd0);
     B(j*length*.324,.365,s*1.077,1.49,.532,.235,0x212930)
    }
   }
   B(0,3.92,0,1.96,.053,.985,0x303b49);for(let a of [-1,1])B(a*.43,3.6,0,.068,.936,.049,0x374146).rotation.z=a*.66
  }
  train.userData.live=false;Land.batch(train,200);train.userData.live=true;
  train.position.set(0,y,z);
  tick.push((dt,t)=>{train.position.x=((t*(urban?15:7.8)+188) % 440)-220});
  for(let dz of [-.757,.757])box(0,y+.044,z+dz,310,.081,.086,0x625f58);
  for(let x=-153;x<155;x+=.79)box(x,y-.049,z,.202,.097,2.12,0x574b45);
  for(let x=-145;x<152;x+=19){
   box(x,y+2.93,z+2.07,.122,6,.122,0x505e64);box(x,y+5.8,z+.71,.121,.085,3.5,0x475358);
   wire([x,y+5.76,z],[x+19,y+5.76,z],.021,.49);wire([x,y+4.046,z],[x+19,y+4.046,z],.02,.09)
  }
 }
 function portal(x,y,z,w=4.6){
  for(let s of [-1,1]){
   tube([x+s*w*.37,y,z],[x+s*w*.32,y+w*.91,z],.05*w,0xc94021,12,.032*w);
   tube([x+s*w*.37,y,z],[x+s*w*.364,y+.43,z],.055*w,0x30343a,12)
  }
  box(x,y+w*.74,z,w*.916,.201,.195,0xba351c);box(x,y+w*.899,z,w*1.08,.262,.31,0xe25727);
  box(x,y+w*.961,z,w*1.144,.16,.434,0x253540);box(x,y+w*.794,z,.41,.59,.161,0x73512f)
 }
 if(id==='steps'){
  lawn(p.asphalt,-.084);let data=buildSuga(root,window.gameRenderer);
  box(0,3.756,12.69,33,7.63,11.46,0x8e8b82);
  ground(0,7.58,12.91,33,11,p.stone,4);
  for(let side of [-1,1]){
   for(let j=0;j<32;j++){
    let d=j*.414,h=7.58*(1-j/32);
    box(side*(16.5+d+.207),h*.5,9.4,.416,h,5.3,0x9e9f90)
   }
   for(let j=0;j<5;j++)tree(side*(4.51+j*2.48),7.63,15.7,4.7+r()*2.9,j%2?'green':'pink');
   for(let i=0;i<3;i++)block(side*1.887,-i*6-2.632,.049,5.28,7.65-2.55*(i+1)-.08,8.62-2.55*i);
   for(let [a,b,w] of [[15.8,6.9,2.65],[23.54,5.91,2.96],[30.31,5.93,2.73],[37.56,5.68,3.05],[44.22,5.49,2.7]])block(side*(w+2.733),-a-b*.5,5.33,b,0,5.41);
   block(side*5.3,3.88,6.36,7.4,-.08,7.72);
   block(side*5.28,6.29,6.28,.155,7.61,9.01);
   block(side*2.04,.78,.11,.13,7.59,12.85);
   for(let j=0;j<5;j++)house(side*(14+r()*1.46),0,-11.38-j*10.01,7.8,7.041,2,side<0?q:-q,j===3?5:j%4);
   for(let j=0;j<6;j++){
    let x=side*(31.52+r()*3),z=-6-j*12.81;
    house(x,0,z,9.5,10.65,2+Math.floor(r()*5),-side*q,j%3?6:7);
    if(j>2)tree(side*23,0,z+2,6+r()*4,j%2?'green':'pink')
   }
   for(let j=0;j<4;j++)house(side*(8.45+j*12.22),0,-56.56-r()*1.73,9.62,8.156,3+Math.floor(r()*3),0,j%2?6:7);
   for(let j=0;j<5;j++)house(side*(7.78+j*10.59),0,-76.72-r()*3,9.17,10.319,4+Math.floor(r()*5),0,j%2?7:6)
   for(let i=0;i<4;i++)house(side*(9+i*9.63),0,25.52,7.82,7.62,2,0,i%4)
  }
  block(0,12.1,34.57,.371,7.58,9.63);
  for(let f=0;f<3;f++)for(let j=0;j<5;j++)block(0,-6*f-.48-j*.96,.052,.961,7.65-2.55*f-.51*(j+1)-.065,8.6-2.55*f-.51*j);
  for(let [a,b,h] of [[-6.35,7,7.78],[-8.83,-6.35,6.78],[-11.57,-8.83,5.49],[-14,-11.57,4.1],[-16.41,-14,2.74]])block(-5.425,(a+b)/2,6.65,b-a,-.08,h);
  block(5.86,-3.5,5.215,9.545,-.08,6.46);block(2.259,-.68,.251,4.76,5.99,9.6);block(5.925,-12,4.886,6.17,-.08,7.14);
  block(-2.18,-22.08,.774,1.258,0,1.87);block(2.13,-20.92,.25,.25,0,7.9);block(-2.16,-17.72,.28,.28,0,12.06);
  for(let z of [-52,46,-114,113])street(0,z,309,8,-.067);
  district(31,()=>-.06,(x,z)=>Math.abs(x)>47||z>40||z<-87,(x,z)=>z>0&&r()<.45?2:6);
  for(let s of [-1,1]){
   street(s*21,0,6,309,-.069);poles(s*21.75,-115,0,18,13);
   for(let i=0;i<8;i++)tree(s*38,-.065,i*13-65,6+r()*4,i%3?'green':'pink')
  }
  for(let j=0;j<4;j++){
   portal(0,0,44+j*3.39,4.27);
   for(let s of [-1,1])tree(s*4.7,0,43+j*3.79,7.61,j%2?'gold':'maple')
  }
  street(0,52,6,52,-.05,false);
  house(0,0,72,12,9,1,pi,4);
  ground(0,-.021,61,17,22,p.stone,5);block(0,12,34.5,.18,7.61,9.625);
  region={ground:(x,z)=>{
    let a=Math.abs(x);
    if(a<2.12&&z>=-16.8&&z<7.1){let d=Math.max(0,-z),f=Math.min(2,Math.floor(d/6));return 7.65-2.55*f-Math.min(4.8,d-6*f)*.53125}
    if(z>=6.98&&z<=18.3&&a<=16.5)return 7.61;
    if(a>16.5&&a<29.75&&z>6.74&&z<12.06)return Math.max(0,7.58*(1-(a-16.5)/13.248));
    return a<8.32&&z<-15&&z>-53?0:-.061
   },spawn:[-.836,.94,1.85,-10.3],spots:[['石阶上口',-.836,.94,1.85,-10.3],['坡脚回望',.77,-20.68,182,6],['屋顶花园',5.89,-3.61,-136,-10,6.451],['稻荷小径',0,39.56,180,1]],season:n=>{let m=data.treeMat,chosen=n?1:0;if(m.map!==m.userData.maps[chosen]){m.map=m.userData.maps[chosen];data.foliageMesh.geometry.setAttribute('color',n?data.flowerColor:data.greenColor)}},update:(dt,t)=>{data.windTime.value=t}}
 }
 if(id==='city'){
  lawn();district(31,()=>0,(x,z)=>(Math.abs(x)>35||Math.abs(z)>35)&&Math.abs(z+62)>10,(x,z)=>r()<.77?7:6);
  for(let a of [-1,1]){
   street(a*17.4,0,9.61,309);street(0,a*17.4,309,9.62,.011);
   for(let i=-3;i<=3;i++){
    tree(a*23.5,0,30*i+10,6.41,'green');lamp(a*22.73,30*i+13)
   }
   for(let i=-4;i<=4;i++)for(let j of [-1,1])box(a*17.41+i*.941,.039,j*11.21,.477,.022,3.916,0xece9d8);
   for(let j=0;j<2;j++){
    let z=j?-34:32;
    house(a*33,0,z,15.76,14.52,j?14:8,a>0?-q:q,j?7:6);
    sign(a*33-8.26*a,9.5,z+4.86,j?'桜通り百貨店':'シネマ風見',1.68,10.33,j?'#cc4746':'#1e6581','#ffedc8',a>0?-q:q,true)
   }
   for(let i=0;i<6;i++)house(a*8,0,35+i*18,7.6,8,3,a*q,5);
   for(let j=0;j<8;j++)house(a*(11+j*18),0,-82,14.76,16,5+Math.floor(r()*10),0,7)
  }
  house(0,0,0,22.48,21,8,0,6);
  ground(0,24.115,0,22.52,21,p.stone,4);
  for(let i of [-1,1]){
   fence(-11,10.33*i,11,10.33*i,24.13,1.13,0x405865);fence(11*i,-10.3,11*i,10.3,24.13,1.13,0x466271)
  }
  for(let i=0;i<7;i++){
    let x=-8+i*2.67;
    box(x,24.368,-7.77,2.48,.54,2.2,0x5b605b);tree(x,24.59,-7.77,2.61+r()*1.7,i%3?'green':'pink')
  }
  block(4.946,-3.108,2.18,2.3,24.09,25.682);block(-4.946,2.856,1.745,1.39,24.09,24.72);
  for(let j=0;j<3;j++){
   let m=new T.MeshBasicMaterial({color:0xf5d594});
   tube([6.44,24,5.28],[6.44,34,5.28],.081,0x6c7270,8);box(6.44,32+j*.66,5.28,2.78,.043,.077,0x636d7a);
   ball(6.44,34,5.28,.12,.16,.12,m)
  }
  // Suspended walkway and open stairs over the railway.
  box(0,5.776,-62,310,.662,6.42,0x858889);block(0,-62,310,6.42,5.44,6.13);tram(-62,6.19,0x159688,true);
  for(let i=-15;i<=15;i++){box(i*10,2.73,-62,1.455,5.47,3.429,0x9a9b93);block(i*10,-62,1.455,3.429,0,5.44)}
  box(0,10.23,-62,5,.36,24,0x54676d);block(0,-62,5,24,10.05,10.43);ground(0,10.429,-62,5,24,p.stone,4);
  for(let a of [-1,1]){
   fence(a*2.42,-74,a*2.42,-50,10.43,1.351,0x23596a);
   for(let j=0;j<43;j++){
    let z=-62+a*(12.21+j*.394),h=10.43*(1-j/43);
    box(0,h-.117,z,4.98,.238,.406,0xc3bdad);block(0,z,4.98,.406,h-.235,h);
    for(let s of [-1,1])if(j%4===0)box(s*2.43,h+.478,z,.068,1.082,.061,0x336779)
   }
   for(let s of [-1,1])tube([s*2.43,11.433,-62+a*12],[s*2.43,1.07,-62+a*28.97],.048,0x326470);
   for(let i=0;i<6;i++)house(a*(13+i*16),0,-46,9.67,10.73,3+i%4,pi,6);
   for(let j=0;j<2;j++)house(a*(8.15+j*5.51),0,-118,5.26,18.78,23,0,7)
  }
  street(0,-62,309,12,0);
  region={ground:(x,z,y=0)=>Math.abs(x)<2.51&&Math.abs(z+62)<29&&y+.53>=10.43*clamp((29-Math.abs(z+62))/17,0,1)?10.43*clamp((29-Math.abs(z+62))/17,0,1):0,
    spawn:[-1,4.11,9,-3,24.134],spots:[['风之天台',-1,4.11,9,-3,24.134],['跨线天桥',.44,-57.3,-68,-12,10.431],['路口街市',-15,14.3,156,1],['高架线下',16,-66,89,-2],['双塔上空',2,-103,158,-18,63,true]]}
 }
 if(id==='coast'){
  beach=z=>z< -22?-.716:z<-2?-.716+(z+22)*.1058:z<7?1.4:1.4+Math.min(12,(z-7)*.196);
  let elev=(x,z)=>beach(z)*(1-smooth(123,150,Math.max(Math.abs(x),z)));
  let geom=new T.PlaneGeometry(310,310,40,155);geom.rotateX(-q);
  let attr=geom.attributes.position,uv=geom.attributes.uv;
  for(let i=0;i<attr.count;i++){let x=attr.getX(i),z=attr.getZ(i);attr.setY(i,elev(x,z)-.043);uv.setXY(i,x/7,z/7)}
  geom.computeVertexNormals();root.add(new T.Mesh(geom,p.sand));
  k.water(0,-.046,-84.24,310.08,141.65,0x217e99);
  box(0,1.171,1.23,310,.432,10.53,0x878378);street(0,3.94,310,5.15,1.413);
  tram(-.52,1.531,0x176652);
  poles(-143,6.98,19,0,16,()=>1.406);
  for(let i of [-1,1]){
   fence(i*3.36,-4.03,i*154,-4.03,1.38,.911,0xf4e6c9);
   box(i*79,1.161,-3.967,151,.424,.561,0x868481);
   for(let j=0;j<21;j++){
    let X=i*3.13;box(X,1.46+j*.182,2.22,.181,.181,.181,j%2?0x373a40:0xf1bf30)
   }
   for(let j of [-1,1]){
    box(i*3.13,4.583,2.22,1.35,.142,.131,0xf0de3e,0,0,j*.71);
    ball(i*3.13+j*.288,3.682,2.22,.243,.243,.103,0x273038);
    let glow=ball(i*3.13+j*.288,3.682,2.32,.163,.163,.058,new T.MeshBasicMaterial({color:0xef493b}));
    glow.userData.live=true;tick.push((dt,t)=>glow.material.color.setHex(Math.sin(t*8)*j>0?0xff4436:0x511b21))
   }
  }
  for(let i=0;i<24;i++)box(0,1.436,-1.77+i*.119,5.861,.12,.106,0x9d8061);
  for(let j=0;j<14;j++){let h=1.37-j*.063; box(0,h-.083,-4.196-j*.494,5.31,.171,.521,0xc7bfa8)}
  for(let i=0;i<6;i++){
   let z=17+i*20,h=beach(z);
   for(let a of [-1,1])for(let j=0;j<6;j++){
    let x=a*(12.8+19.4*j); 
    box(x,h-1.395,z,16.632,2.766,15.62,0x9d988e);
    house(x,h,z,8.82+r()*3,8,2,pi,i===0&&j%2===0?5:Math.floor(r()*5));
    tree(x+6,h,z+4,4.516+r()*2,j%3?'pine':'green')
   }
  }
  for(let i=0;i<148;i++){
   let z=7+i,y=elev(0,z);
   box(0,y-.185,z,8.16,.382,1.362,0x777676,-0,-(elev(0,z+1)-y));
   for(let s of [-1,1])box(s*3.54,y+.017,z,.097,.033,1.122,0xddd6bf,0,-(elev(0,z+1)-y))
  }
  let island=[-53,-81];
  for(let n=0;n<34;n++){
   let a=n*2.4,x=-53+Math.cos(a)*(.25+r())*15,z=-81+Math.sin(a)*(r()+.45)*9;
   ball(x,-.799,z,4+r()*5,2+r()*4,4+r()*4,0x687674);
   tree(x,2.5,z,3+r()*5,'pine')
  }
  ball(-53,-1,-81,16,6,12,0x597556,18);
  for(let n=0;n<6;n++)tube([-53,4.5+n*1.88,-81],[-53,6.39+n*1.88,-81],1.64-.126*n,n%2?0xd95341:0xf7f2e3,14,1.51-.126*n);
  tube([-53,15.791,-81],[-53,16.061,-81],1.886,0x424b58,16);
  tube([-53,16.061,-81],[-53,17.48,-81],1.064,new T.MeshBasicMaterial({color:0xffed84}),16);
  tube([-53,17.48,-81],[-53,18.44,-81],1.531,0x973b2a,16,.042);
  for(let j=0;j<14;j++){
   let x=23+j*1.68;
   box(x,.432,-19,.194,2.31,.194,0x735748);box(x,.432,-22,.194,2.31,.194,0x735748)
  }
  for(let j=0;j<62;j++)box(34,.848,-20.5+j*.01,.338,.111,3.186,p.cedar).position.x=24+j*.355;
  for(let j=0;j<22;j++)box(24,.853,-20.61+j*.376,2.697,.12,.371,p.cedar);
  for(let j=0;j<19;j++){
   let x=20+r()*92,z=-46-r()*89;
   box(x,.066,z,3.341,.502,1.229,0xe4e4dc);
   box(x,1.875,z,.039,4.027,.053,0x7a7265);
   let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([-.046,.629,0,-1.62,.61,0,-.06,3.88,0],3));g.computeVertexNormals();
   let sail=new T.Mesh(g,new T.MeshLambertMaterial({side:T.DoubleSide,color:j%3?0xffeee1:0xff7766}));sail.position.set(x,0,z);root.add(sail)
  }
  region={ground:(x,z)=>{
    if(x>22.6&&x<46&&Math.abs(z+20.36)<1.52||Math.abs(x-24)<1.365&&z< -12.62&&z>-20.73)return .92;
    if(z<=-4.2&&z>-11.1&&Math.abs(x)<2.66)return 1.43+(z+4.196)*.128;
    let b=elev(x,z),v=Math.hypot((x+53)/16,(z+81)/12);
    if(v<1)return Math.max(b,-1+6*Math.sqrt(1-v*v));
    if(z> -4.2&&z<7)return 1.423;
    if(z>=9.19&&z<124.82&&Math.abs(x)>4.48&&Math.abs(x)<118.12&&Math.abs((z-7)%20-10)<7.811&&Math.abs((Math.abs(x)-3.1)%19.4-9.7)<8.317)return Math.max(b,beach(17+Math.floor((z-7)/20)*20));
    return Math.max(-.052,b)
   },spawn:[.28,15.6,-6,-9],spots:[['坂下道口',.28,15.6,-6,-9],['海边栈桥',25,-17.42,-46,-4],['潮声长街',-48,3.54,83,-6],['白塔外海',-34,-89,-118,-12,14,true]]}
 }
 if(id==='town'){
  lawn(p.earth);district(31,()=>0,(x,z)=>Math.max(Math.abs(x),Math.abs(z))>42,(x,z)=>r()<.26?5:Math.floor(r()*5));
  for(let z of [-47,-22,5.7,26,48,80])street(0,z,309,5.64);
  for(let x of [-47,-21,11.5,48,79])street(x,0,5.26,309,.013);
  poles(-18,-18,0,16,9);poles(-78,3.612,17,0,12);
  for(let i=-2;i<=2;i++)for(let s of [-1,1]){
   if(i!==0)house(i*15,-.004,-32,9,8,2,0,i<0?4:5);
   house(s*34,0,-16+10*(i+2),7.79,7.68,2,s>0?-q:q,i%2?1:3)
  }
  for(let x of [-13,-2,24,35])house(x,0,37,9.6,9.56,2,pi,5);
  for(let z of [-12,15])house(-13,0,z,8,8,2,q,2);
  ground(1,.012,-7.27,17.31,19.51,p.turf,4.69);ground(.23,.028,-.49,2.553,8,p.stone,2.8);
  for(let s of [-1,1]){
   for(let j=0;j<9;j++){
    let x=s*7.41,z=1.68-j*2;
    box(x,.639,z,.163,1.26,2.004,0xb6b0a5);box(x,1.288,z,.207,.09,2.02,0x6c7375);
    if(j%3===0)tree(x-s*.754,.017,z,3+r()*2,j%2?'maple':'green')
   }
   for(let i=0;i<5;i++){let x=s*(1.83+1.201*i);box(x,.668,2.441,1.204,1.36,.171,0xb4aa98);box(x,1.37,2.441,1.206,.111,.245,0x5c6463)}
   block(s*7.41,-6.314,.163,18,0,1.32);block(s*4.22,2.44,5.98,.17,0,1.41);
   box(s*1.24,.932,2.44,.395,1.837,.329,0xb8ad9f);
   box(s*1.24,1.874,2.44,.448,.113,.428,0x484c58)
  }
  sign(-1.241,1.32,2.624,'朝 霧',.233,.446,'#805638','#fff1d5',0,true);
  // Walkable two-storey home, with open entrance and a staircase in the back.
  const wall=(x,y,z,w,h,d,m)=>{box(x,y,z,w,h,d,m);block(x,z,w,d,y-h/2,y+h/2)};
  const plaster=0xf2debb,oak=0x75482d;
  box(0,.155,-6.37,10.85,.32,8.58,p.cedar);
  for(let s of [-1,1]){
   wall(s*2.983,1.541,-2.195,4.39,2.861,.138,plaster);
   wall(s*5.146,1.537,-6.37,.131,2.851,8.47,plaster);
   wall(s*4.595,4.475,-7.26,.14,2.98,6.541,0xf1e8d2);
   wall(s*3.342,4.474,-4.036,2.51,2.986,.126,0xe9dcbe);
   for(let z of [-2.23,-6.37,-10.44])box(s*5.15,1.664,z,.219,3.24,.217,oak);
   box(s*2.99,1.74,-2.101,3.22,1.731,.059,0x56768a);
   for(let i=0;i<9;i++)box(s*2.99+(i-4)*.407,1.737,-2.06,.04,1.752,.051,0x4d453c);
   for(let v of [.875,1.74,2.586])box(s*2.99,v,-2.059,3.317,.064,.046,0x48443d)
  }
  wall(0,1.47,-10.49,10.31,3.014,.14,plaster);wall(0,4.498,-10.49,9.25,3.034,.146,plaster);
  box(0,2.805,-2.182,2.08,.49,.173,oak);
  box(0,3.067,-3.406,11.34,.241,4.323,p.tile);box(-.864,3.078,-8.095,8.702,.201,5.06,p.cedar);
  box(0,3.186,-4.27,9.334,.079,2.55,p.cedar);box(-.57,3.186,-8.076,8.09,.079,5.08,p.cedar);
  box(0,3.249,-4.056,4.53,.124,1.31,p.cedar);
  block(0,-3.406,11.34,4.322,2.946,3.219);block(-.881,-8.08,8.67,5.034,2.972,3.225);
  for(let j=0;j<17;j++)box((j-8)*.25,3.691,-3.434,.045,.85,.043,0x485261);
  box(0,4.117,-3.431,4.32,.073,.074,0x39576c);
  for(let i=0;i<15;i++){
   let h=.317+(i+1)*.1924;box(4.029,h-.109,-5.76-i*.295,1.063,.213,.305,p.cedar)
  }
  for(let i of [-1,1]){
   box(0,6.534,-7.286+i*2.03,10.61,.165,4.369,p.tile,0,i*.317);
   box(0,5.921,-7.287+i*4.085,10.773,.221,.148,0x38464c)
  }
  box(0,7.282,-7.286,10.746,.199,.266,0x3b454a);
  for(let z of [-6.14,-7.927,-9.743])for(let x of [-3.881,-2.088,-.297,1.51]){
   box(x,.323,z,1.768,.043,1.764,0xb1b57a);box(x-.877,.35,z,.044,.013,1.769,0x577764)
  }
  function table(x,y,z,w,h,d){
   box(x,y+h,z,w,.084,d,oak);
   for(let a of [-1,1])for(let b of [-1,1])box(x+a*w*.427,y+h*.5,z+b*d*.407,.084,h,.084,oak);
   block(x,z,w,d,y,y+h+.043)
  }
  table(-1.41,.364,-6.381,2.055,.43,1.256);
  for(let s of [-1,1]){box(-1.38,.418,-6.38+s*1.19,.692,.119,.668,0x659b9c);tube([-1.39,.836,-6.38+s*.399],[-1.39,.981,-6.38+s*.399],.074,0xe9efee,12)}
  table(-1.69,3.223,-8.1,2.28,.761,.827);
  for(let i=0;i<11;i++)box(-2.55+i*.075,4.136,-8.22,.072,.298+r()*.12,.231,[0x405465,0xcd7159,0x818f66][i%3]);
  box(1.47,3.322,-8.608,1.21,.257,2.211,0x689d9e);box(1.46,3.516,-9.456,.743,.149,.433,0xf5edd9);
  for(let y of [2.691,5.637])tube([-.91,y,-7],[-.91,y+.127,-7],.415,new T.MeshBasicMaterial({color:0xfff5cf}),16);
  for(let j=0;j<2;j++){
   let b=new T.PointLight(0xffe8be,5,7);b.position.set(-.91,2.57+2.98*j,-7);root.add(b)
  }
  window.detailHome?.(k);
  // School yard, swings, field and wisteria arbor.
  ground(21,.019,-6.79,14.77,24.651,p.earth,5);tree(25,0,-13,8.8,'green');
  for(let j of [17,22]){
   for(let s of [-1,1]){
    tube([j+s*1.25,0,-7],[j,2.979,-7],.063,0x319c9d);
    tube([j+s*1.25,0,-10],[j,2.979,-10],.063,0x319c9d)
   }
   tube([j,2.99,-6.81],[j,2.99,-10.19],.082,0xeb6f4b);
   for(let s of [-1,1])tube([j,2.99,-8.5+s*.366],[j,.519,-8.5+s*.366],.017,0x434751);
   box(j,.505,-8.5,.554,.122,.846,0xedb730)
  }
  for(let j=0;j<8;j++){tree(16+j*1.65,0,-17.31,4.7,'pink');tree(-4+j*1.527,0,21.611,6.2,j%2?'green':'gold')}
  ground(1,.027,15.681,18.428,11.229,p.turf,7);fence(-8,10,10,10,0,.878);
  region={ground:(x,z,y=0)=>{
    if(Math.abs(x)<5.44&&z< -2.024&&z> -10.61){
     if(x>3.493&&x<4.587&&z< -5.592&&z> -10.27)return .34+clamp((-5.592-z)/4.41,0,1)*2.876;
     if(y>2.67&&z< -3.39&&Math.abs(x)<4.682)return 3.221;
     return .345
    }
    return .037
   },spawn:[.03,7.642,0,-4],spots:[['朝雾家门前',.03,7.642,0,-4],['和室',.17,-3.27,-26,-10,.346],['二楼书房',.45,-4.97,-9,-9,3.223],['秋千空地',19.76,-.538,3,-6],['旧商店街',8.322,28,-77,1]]}
 }
 streetDetails(id,k,{fence,poles,wire,beach,street,lamp,tick});
 const hook=region.update;region.update=(dt,t)=>{hook?.(dt,t);for(let f of tick)f(dt,t)};
 return region
}
window.streets=streets;
})();
