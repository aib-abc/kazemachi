// Asagiri House. Coordinates in metres. The entrance and east staircase stay clear.
// All surfaces go through Land.batch with the other static town objects.
window.detailHome=function(k){
'use strict';
const {box:B,ball,tube:C,ground:G,tex,sheet:S,root,palette:p,block,THREE:T}=k,
      R=Land.rng(832058),pi=Math.PI,q=pi/2,D=[-1,1],
      ink=0x353546,slate=0x36475c,slateLit=0x667e88,oak=0x6c4532,wood=0x925a38,birch=0xc1814f,
      ivory=0xffebc9,brass=0xd9a155,clay=0xbc5d40;
function paint(w,h,draw){
 return new T.MeshLambertMaterial({map:tex(w,h,(c,w,h)=>{
   const rect=(col,x,y,a,b)=>{c.fillStyle=col;c.fillRect(x,y,a,b)};
   const wash=(a,b)=>{let g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,a);g.addColorStop(1,b);rect(g,0,0,w,h)};
   const dot=(col,x,y,a,b=a,ang=0)=>{c.fillStyle=col;c.beginPath();c.ellipse(x,y,a,b,ang,0,2*pi);c.fill()};
   draw(c,w,h,rect,wash,dot)
 })})
}
const roof=paint(512,512,(c,w,h,F)=>{
 for(let i=0;i<16;i++)for(let j=0;j<12;j++){
   const x=i*32,y=j*h/12,d=h/12;
   let g=c.createLinearGradient(x,0,x+32,0);
   ['#404c61','#708998','#466074','#2d4157','#344b63','#23364e'].forEach((col,n)=>g.addColorStop([0,.125,.29,.63,.93,1][n],col));
   F(g,x,y,32,d+1);F(R()<.5?'#fff1cc0b':'#1f294215',x,y,32,d);
   F('#1a223986',x,y,32,6);F('#16253d',x,y+d-2.5,32,3);F('#e8faff72',x,y+d-4,31,1.4);
   F('#e3f7ff43',x+4,y+9,1.5,26*R())
 }
});
const stone=paint(768,256,(c,w,h,F,wash,dot)=>{
 wash('#b7b5ac','#948f81');
 for(let j=0;j<6;j++)for(let i=0;i<10;i++){
   let x=i*76.8,y=j*h/6;
   F(['#d2cbb9','#dad3bf','#d1cab7','#d5d0bc'][Math.floor(4*R())],x+1.7,y+1.6,75,41);
   F('#fff9ea8f',x+2,y+2,74,2);F('#786e682e',x+74,y+1,2,42);
   if(j===1&&i%3!==0){
     F('#7e776f',x+7,y+7,63,30);F('#464648',x+9,y+8,61,25);
     for(let n=0;n<3;n++){let v=x+14+18*n;F('#ada99d',v,y+7,7,28);F('#f0e8d3',v+2,y+7,5,27)}
   }
 }
 for(let i=0;i<15000;i++)F(R()<.43?'#684f4623':'#fcfbf529',R()*w,R()*h,R()*2.4+.23,R()*2.4+.23);
 let g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#2935474f');g.addColorStop(.16,'#39426200');g.addColorStop(.61,'#203d4800');g.addColorStop(1,'#253b4976');F(g,0,0,w,h);
 for(let i=0;i<420;i++)dot('#364c4926',R()*w,h-24*R()**3,R()*7,R()*8)
});
const glass=paint(512,384,(c,w,h,F,wash,dot)=>{
 wash('#26425d','#9ccddd');
 for(let i=0;i<72;i++){
   const x=R()*w,y=181+R()*26+x*.096;
   dot('#f1f8fb46',x,y,9+42*R(),2+14*R())
 }
 for(let i=0;i<18;i++){
   let x=i*31,y=266+61*R();F('#34506681',x,y,33,145);
   F('#d6edd689',x,y,33,4);for(let j=0;j<3;j++)F('#d2eceb37',x+4+9*j,y+19,5,13)
 }
 for(let i=0;i<32;i++)dot('#34545c96',w*R(),359+R()*42,46*R(),35*R());
 for(let s of D)for(let i=0;i<78;i++){
   let x=s<0?i:w-i-1;
   c.beginPath();c.moveTo(x,0);c.quadraticCurveTo(x-s*3,225,x-s*12,264);c.lineTo(x+s*18,h);c.lineTo(x+s*17,h);c.quadraticCurveTo(x-s*2,268,x-s,0);c.closePath();
   c.fillStyle='rgba(251,242,211,'+(.49+.175*Math.cos(i*.41))+')';c.fill();
 }
 for(let x of [113,141,309,355]){
   c.fillStyle='#fffdf223';c.beginPath();c.moveTo(x,0);c.lineTo(x+R()*55,0);c.lineTo(x-110,h);c.lineTo(x-122,h);c.fill()
 }
 F('#1a293947',0,0,w,53);F('#1222373d',0,0,w,15);F('#fffde63f',0,h-7,w,7)
});
glass.userData.windows=1;
const paper=paint(384,256,(c,w,h,F,wash)=>{
 wash('#ccb99e','#fff0ca');
 for(let i=0;i<5000;i++)F('#815d4516',R()*w,R()*h,1,2+3*R());
 for(let x=0;x<385;x+=48){F('#7b553d',x-2,0,4,h);F('#d9ac78',x+1,0,1,h)}
 for(let y=0;y<257;y+=51.2){F('#84573b',0,y-2,w,4);F('#c99a67',0,y+1,w,1)}
});
const floor=paint(512,512,(c,w,h,F)=>{
 F('#bcb27a',0,0,w,h);
 for(let i=0;i<w;i+=3)F(i%2?'#e5d99c96':'#73583942',i,0,1,h);
 for(let i=0;i<h;i+=12)F('#6c713637',0,i,w,2);
 for(let y of [0,h/2,h-1])F('#445c48',0,y,w,3);
 for(let x of [0,w-15]){
   F('#324f49',x,0,15,h);F('#698165',x+2,0,11,h);
   for(let y=0;y<h;y+=12){F('#a2aa64',x+5,y,5,4);F('#284c42',x+6,y+5,3,6)}
 }
});
const timber=paint(512,512,(c,w,h,F)=>{
 for(let i=0;i<16;i++){
   let y=i*32;F(['#ad6d41','#a06442','#a66b45','#ac7045'][i%4],0,y,w,32);
   for(let j=0;j<260;j++)F(R()<.5?'#ffbf7521':'#431f1e17',w*R(),y+R()*32,20+120*R(),.55+R());
   F('#60402d',0,y,w,1.8);F('#efaf75',0,y+2,w,1);F('#513024bc',Math.round(8*R())*64,y,2,32)
 }
});
const lamp=new T.MeshLambertMaterial({color:0xffe0a7,emissive:0xffaa35});lamp.userData.washi=1;
const hydrangea=paint(256,256,(c,w,h,F,wash,dot)=>{
 for(let j=0;j<140;j++){
   let a=R()*2*pi,r=83*Math.sqrt(R()),x=127+r*Math.sin(a),y=157+.71*r*Math.cos(a);
   dot(['#194b3b','#236541','#477f31','#81a737'][Math.floor(R()*4)],x,y,12+R()*27,6+R()*11,a);
   dot('#d4ed922f',x,y,23,.86,a)
 }
 for(let [x,y,d] of [[67,124,42],[174,132,37],[120,80,46],[132,159,32]]){
   dot('#30456b',x,y,d,d*.89);
   for(let n=0;n<105;n++){
     let a=R()*pi*2,r=d*Math.sqrt(R()),sx=x+r*Math.sin(a),sy=y+.83*r*Math.cos(a);
     let col=['#f2f3ff','#b8defa','#94aff0','#7d8cda','#7374b9','#595ca9'][Math.min(5,Math.floor(1+(sy-y+d)*1.8/d+R()*1.6)-1)];
     for(let j=0;j<4;j++){let t=a+j*q;dot(col,sx+3*Math.sin(t),sy+3*Math.cos(t),3.5,2.8,-t)}
     dot('#ffefc1',sx,sy,1.5)
   }
 }
});hydrangea.alphaTest=.43;hydrangea.side=T.DoubleSide;
function bloom(x,y,z,w){
 for(let j=0;j<4;j++)S(x+(R()-.5)*w*.23,y+w*.39,z+(R()-.5)*w*.24,w,w,hydrangea,j*1.93,j===3?-1.21:-.37+R()*.24)
}
function hedge(x,y,z,d,tall=.6){
 const h=tall*d;
 for(let i=0;i<10;i++){
   const a=i*2.401,dz=Math.sin(a)*d,dx=Math.cos(a)*d;
   let o=S(x+dx*.252,y+h*(.48+R()*.51),z+dz*.196,d*(.89+.45*R()),h*(1.04+.47*R()),p.green,pi*.65*i,i>6?-1.21:-.42+R()*.51);
   o.rotation.z=.69*(R()-.5)
 }
}
function segment(a,b,w,h,color){
  let dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2];
  let v=B((b[0]+a[0])*.5,(b[1]+a[1])*.5,(b[2]+a[2])*.5,w,Math.hypot(dx,dy,dz),h,color);
  v.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),new T.Vector3(dx,dy,dz).normalize())
}
function gable(x,y,z,w,h,rot,col){
 let m=new T.BufferGeometry();
 m.setAttribute('position',new T.Float32BufferAttribute([-w*.5,0,0,w*.5,0,0,0,h,0],3));m.computeVertexNormals();
 const o=new T.Mesh(m,k.mat(col));o.position.set(x,y,z);o.rotation.y=rot;root.add(o)
}
// Glazed ceramic pantiles, white bargeboards, verging and a projecting gable.
for(let s of D){
 let mid=-7.286+s*2.03;
 B(0,6.626,mid,10.66,.047,4.393,roof,0,s*.317);
 B(0,5.857,-7.286+s*4.121,10.746,.065,.161,ivory);
 B(0,5.94,-7.286+s*4.16,10.82,.092,.113,slate);
 B(0,6.543,mid,10.698,.032,4.397,ivory,0,s*.317);
 B(0,5.857,-7.286+s*3.24,9.5,.22,.173,oak);
 gable(s*4.614,5.939,-7.286,8.022,1.205,s*q,0xeedcba);
 for(let i of D){
   B(s*5.33,6.541,-7.286+i*2.055,.109,.184,4.382,slate,0,i*.317);
   B(s*5.312,6.439,-7.286+i*2.055,.089,.082,4.382,ivory,0,i*.317)
 }
 for(let a of [-10.43,-4.058])B(s*4.58,4.474,a,.177,3.06,.182,oak);
 B(s*4.528,4.213,-3.926,.094,2.942,.092,0x525354);
 segment([s*4.528,5.586,-3.926],[s*4.537,5.935,-3.112],.104,.092,0x525354);
 for(let y of [3.51,5.251])B(s*4.525,y,-3.924,.131,.052,.121,0x9f967e);
 B(s*4.693,6.42,-7.286,.075,.965,.155,oak);
 for(let i of D)B(s*4.691,6.194,-7.286+i*1.619,.081,.475,.106,oak);
 B(s*4.699,5.948,-7.286,.09,.177,6.669,oak);
 B(s*4.72,3.203,-7.286,.236,.225,6.733,oak)
}
B(0,7.375,-7.286,10.815,.145,.194,slateLit);
B(0,7.466,-7.286,10.84,.075,.121,slate);
for(let j=0;j<30;j++)B(-5.342+j*.368,7.383,-7.286,.029,.146,.204,slate);
const bay=-3.196;
gable(bay,5.807,-3.056,3.664,1.332,0,0xffebc9);
B(bay,5.852,-3.049,3.651,.174,.134,oak);
B(bay,6.405,-3.019,.112,1.066,.092,oak);
for(let s of D){
 B(bay+s*.91,6.498,-4.543,2.309,.124,3.388,roof,0,0,-s*.62);
 B(bay+s*.933,6.483,-2.859,2.407,.195,.196,slate,0,0,-s*.62);
 B(bay+s*.911,6.346,-2.88,2.274,.091,.13,ivory,0,0,-s*.62);
 B(bay+s*.751,6.174,-3.019,.099,.58,.096,oak)
}
B(bay,7.195,-4.636,.239,.147,3.64,slate);
B(bay,6.321,-2.961,.809,.246,.122,ink);
for(let i=0;i<3;i++)B(bay,6.257+.076*i,-2.899,.793,.022,.069,birch,0,.17);
for(let s of D){
 // Sloping lean-to roofs over the front windows.
 B(s*3.973,3.328,-2.538,3.431,.112,3.009,roof,0,.192);
 B(s*3.973,3.006,-1.056,3.47,.145,.134,slate);
 B(s*3.973,2.922,-1.078,3.509,.057,.124,ivory);
 for(let i of D)B(s*3.974+i*1.688,3.289,-2.545,.116,.132,3.022,slate,0,.192);
 for(let j=0;j<9;j++)B(s*(2.501+j*.366),2.867,-1.673,.069,.11,1.102,oak);
 B(s*5.276,1.535,-2.062,.093,2.982,.098,slateLit);
 segment([s*5.276,2.689,-2.062],[s*5.276,2.952,-1.088],.1,.095,slateLit);
 for(let j=0;j<3;j++)B(s*5.275,.42+j*.985,-2.061,.126,.06,.128,slate);
 B(s*5.154,2.849,-6.397,.179,.218,8.481,oak);
 B(s*5.162,.364,-6.397,.218,.259,8.456,oak);
 B(s*5.164,3.002,-7.993,1.043,.138,5.048,roof,0,0,-s*.251)
}
B(0,3.126,-1.69,4.521,.151,1.106,roof,0,.143);
B(0,2.978,-1.143,4.591,.123,.138,slate);
B(0,2.879,-1.171,4.6,.071,.123,ivory);
// Front second-storey open gallery and sliding screens.
B(0,3.312,-3.426,4.51,.166,.128,wood);
for(let s of D){
 B(s*2.115,4.527,-3.953,.141,2.819,.233,oak);
 B(s*2.117,3.738,-3.447,.084,.968,.094,oak);
 B(s*2.099,4.128,-3.734,.094,.071,.644,wood);
 B(s*2.106,3.502,-3.734,.069,.062,.643,wood);
 B(s*1.832,4.505,-3.977,.414,2.246,.056,paper);
 for(let dx of [-.24,.24])B(s*1.842+dx,4.505,-3.957,.062,2.387,.088,oak)
}
B(0,4.167,-3.425,4.457,.06,.141,wood);
B(0,5.633,-4.028,4.223,.324,.182,wood);
B(0,5.649,-3.924,4.027,.205,.042,paper);
B(0,5.446,-4.017,4.235,.074,.228,oak);
// Windows, timber trim and internal shoji screens share one orientation system.
function windowBay(x,y,z,ry,w,h,depth=.167,n=4,front=false){
 let sn=Math.sin(ry),cs=Math.cos(ry);
 const place=(u,v,z0)=>[x+cs*u+sn*z0,y+v,z-sn*u+cs*z0];
 const box=(u,v,d,a,b,t,col)=>B(...place(u,v,d),a,b,t,col,ry);
 S(...place(0,0,.016),w,h,glass,ry);
 box(0,0,-.011,w+.113,h+.115,.044,oak);
 for(let s of D){
  box(0,s*h*.5,.052,w+.151,.081,.119,oak);
  box(s*w*.5,0,.056,.074,h,.114,oak)
 }
 if(!front){
  for(let j=1;j<n;j++)box((j/n-.5)*w,0,.057,j===n/2?.058:.033,h,.062,oak);
  box(0,.216*h,.057,w,.042,.053,oak)
 }
 box(0,-h*.5-.064,.105,w+.281,.065,.249,birch);
 box(0,h*.5+.114,.123,w+.348,.062,.356,slate);
 if(ry===-q&&z<-7)return;
 S(...place(0,0,-depth),w,h,paper,ry+pi);
 for(let s of D){
  box(0,s*h*.5,-depth-.022,w+.146,.082,.06,wood);
  box(s*w*.5,0,-depth-.022,.079,h,.078,wood)
 }
 box(0,0,-depth-.037,.06,h,.059,wood);
 box(0,-h*.5-.084,-depth-.052,w+.216,.084,.137,oak)
}
for(let s of D){
 windowBay(s*2.99,1.739,-2.061,0,3.222,1.702,.215,8,true);
 windowBay(s*3.317,4.604,-3.945,0,1.816,1.25,.172);
 for(let z of [-4.368,-8.276])windowBay(s*5.237,1.711,z,s*q,2.405,1.413,.181);
 windowBay(s*4.687,4.652,-7.371,s*q,2.823,1.37,.184);
 windowBay(s*2.648,1.788,-10.589,pi,2.403,1.341,.182);
 windowBay(s*2.386,4.676,-10.589,pi,2.201,1.41,.182)
}
// Gate: a pair of plaster piers, copper letterbox, weathered blocks and lanterns.
for(let s of D){
 const x=1.24*s;
 for(let d of D){
   S(s*4.33,.669,2.441+d*.094,5.787,1.312,stone,d===1?0:pi);
   for(let j=0;j<3;j++)S(s*7.41+d*.092,.637,-.322-j*6,6.014,1.243,stone,d*q)
 }
 B(s*4.336,.076,2.44,5.843,.133,.217,0x848174);
 for(let j=0;j<12;j++)B(s*(1.687+.484*j),1.434,2.44,.467,.041,.271,0x6b777a);
 B(s*7.296,.711,2.42,.31,1.42,.34,0xadab9a);
 B(s*7.296,1.451,2.42,.372,.082,.432,slate);
 B(x,.158,2.44,.478,.297,.422,0x757572);
 B(x,1.781,2.44,.458,.072,.398,0x6b6461);
 B(x,1.963,2.44,.362,.089,.326,0x384557);
 B(x,2.147,2.44,.221,.321,.226,lamp);
 B(x,2.318,2.44,.381,.052,.39,ink);
 C([x,2.327,2.44],[x,2.441,2.44],.238,slate,4,.048).rotation.y=.7854;
 for(let i of D)for(let j of D)B(x+i*.124,2.145,2.44+j*.121,.024,.307,.021,slate);
 B(x,2.118,2.44,.271,.026,.266,slate);
 // Sliding wooden gate leaves parked against the garden wall.
 for(let j=0;j<11;j++)B(s*(1.423+.075*j),.754,2.246,.054,1.441,.052,wood);
 for(let y of [.181,1.353])B(s*1.788,y,2.247,.882,.087,.089,oak);
 // Two stepped flights of stone to the threshold.
 for(let j=0;j<10;j++)B(.005+s*.611,.042,2.843-j*.51,1.198,.023,.491,[0xc7b79f,0xb4af9d,0xc5bfb4,0xb9b6a6][(j+(s+1)*2)%4]);
 B(1.241*s,.064,.269,.089,.078,4.376,0x837d72);
 // Flowering border on both sides of the entrance.
 for(let j=0;j<8;j++){
   let t=1.623+j*.664;
   hedge(s*t,.063,1.531+.042*R(),.89+R()*.24,1.08+.25*R());
   if(j%2===0)bloom(s*t,.447,1.558,.69+R()*.336)
 }
 for(let j=0;j<5;j++){
   hedge(s*6.924,.013,-2.345-j*2.539,1.19,.69);
   bloom(s*(2.081+j*.815),.083,-1.492,.938+R()*.226)
 }
 for(let j=0;j<6;j++){
   let x=s*(1.981+.94*j),z=2.692;
   hedge(x,.013,z,.687,.72);
   if(j%2===0)bloom(x+s*.076,.092,z+.035,.646)
 }
 for(let j=0;j<3;j++)hedge(s*6.58,.037,.183-j*4.59,1.277,1.2);
 B(1.72*s,.215,.464,.788,.414,.216,p.cedar);
 B(1.72*s,.418,.464,.843,.062,.285,birch);
 bloom(1.72*s,.373,.437,.817)
}
B(-1.24,1.328,2.612,.302,.545,.021,oak);
B(-1.24,.949,2.631,.134,.184,.047,ink);
B(-1.24,.982,2.658,.072,.039,.011,slateLit);
ball(-1.24,.909,2.661,.021,.021,.009,brass,6);
B(1.243,1.209,2.693,.438,.454,.218,0xb53c32);
B(1.243,1.455,2.684,.493,.062,.282,0xe54e34,0,.115);
B(1.243,1.391,2.809,.334,.047,.051,0x5d3433);
B(1.243,1.267,2.817,.124,.018,.011,ivory);
B(1.243,1.222,2.817,.124,.018,.011,ivory);
B(1.243,1.182,2.817,.016,.088,.011,ivory);
B(1.243,1.043,2.803,.412,.025,.022,0x8b3427);
ball(1.382,1.197,2.816,.019,.019,.016,brass,6);
// Genkan step, lintel, half-open sliding lattice and porch sconce.
B(0,.091,-1.721,2.116,.182,.743,0xb6a990);
block(0,-1.721,2.116,.743,0,.182);
B(0,.267,-1.99,1.931,.079,.277,oak);
B(0,2.788,-2.068,1.453,.228,.069,paper);
B(0,2.626,-2.018,1.772,.089,.171,wood);
for(let s of D){
 B(s*.816,1.436,-2.049,.143,2.373,.186,oak);
 B(s*1.041,1.451,-2.053,.361,2.174,.124,0x473530);
 B(s*1.04,1.521,-1.978,.283,1.816,.033,paper);
 for(let i=0;i<4;i++)B(s*(.903+i*.093),1.495,-1.954,.026,1.944,.042,wood);
 for(let y of [.56,1.341,2.449])B(s*1.046,y,-1.953,.356,.069,.044,wood);
 B(s*.952,2.782,-1.663,.109,.164,.837,oak);
 segment([s*.952,2.493,-2.005],[s*.952,2.783,-1.434],.079,.082,wood)
}
C([0,2.634,-1.512],[0,2.899,-1.512],.137,lamp,8);
for(let y of [2.616,2.873])C([0,y,-1.512],[0,y+.039,-1.512],.161,ink,8);
// Plastered walls, exposed beams, woven mats and wood floors.
G(0,.329,-3.697,10.13,2.881,timber,4.39);
G(0,3.234,-4.698,9.125,1.436,timber,5.16);
G(-.615,3.24,-7.826,7.746,4.963,timber,4.65);
for(let z of [-6.14,-7.927,-9.61])for(let x of [-3.881,-2.088,-.297,1.51])S(x,.357,z,1.785,1.777,floor,0,-q);
for(let y of [.391,3.368]){
 let w=y>1?4.51:5.07;
 B(0,y,-10.382,2*w,.151,.084,wood);
 B(0,y+2.379,-10.367,2*w,.138,.087,oak);
 for(let s of D){
   B(s*w,y,-7.243,.118,.16,6.288,wood);
   B(s*w,y+2.433,-7.243,.172,.163,6.288,oak);
   B(s*w,y+1.194,-10.354,.169,2.646,.175,wood)
 }
 B(0,y+2.475,-7,2*w-.519,.061,.058,oak)
}
B(0,5.837,-7.299,9.161,.089,6.535,timber);
for(let j=0;j<9;j++)B(-4.13+j*1.032,5.762,-7.29,.094,.069,6.376,oak);
for(let j=0;j<6;j++)B(-4.472+j*1.431,2.909,-7.738,.086,.115,5.36,oak);
// West wall alcove with lacquered drawers, tea ceramics and seasonal hanging scroll.
const scroll=paint(128,306,(c,w,h,F,wash,dot)=>{
 wash('#e6d5aa','#fdf2d8');
 dot('#cf6042',83,83,24);
 for(let j=0;j<4;j++){
  c.fillStyle=['#b2beba','#91a5a9','#6a8b8a','#426e6e'][j];
  c.beginPath();c.moveTo(0,h);for(let i=0;i<=130;i+=2)c.lineTo(i,143+j*29+Math.sin(i*.049+j*.92)*28+8*R());c.lineTo(w,h);c.fill()
 }
 for(let i=0;i<6;i++){let x=R()*122;F('#294e49',x,214,2,103);
  for(let j=0;j<13;j++)dot('#294e49',x+(R()-.5)*24,209+41*R(),R()*11,5*R())
 }
 F('#942e21',105,271,12,18)
});
B(0,1.773,-10.322,.963,1.761,.054,0x556a58);
S(0,1.79,-10.29,.784,1.39,scroll);
for(let y of [.889,2.65])B(0,y,-10.289,1.041,.041,.041,oak);
for(let y of [1.185,4.344]){
 const x=y>2?-4.212:-4.78,z=y>2?-8.872:-7.893;
 B(x-.08,y,z,.409,1.655,2.512,oak);
 for(let l=0;l<5;l++)B(x,y-.814+l*.402,z,.524,.057,2.54,birch);
 for(let s of D)B(x,y,z+s*1.235,.51,1.645,.068,wood);
 for(let i=0;i<4;i++)B(x+.08,y-.619,z+(i-1.5)*.611,.358,.302,.595,wood);
 for(let i=0;i<4;i++)B(x+.273,y-.589,z+(i-1.5)*.611,.041,.04,.164,brass);
 for(let j=1;j<4;j++)for(let i=0;i<23;i++){
   if((j+i)%17===0)continue;
   const h=.232+.093*R(),v=y-.776+.402*j+h*.5,u=z+(i-11)*.101;
   B(x+.051,v,u,.318,h,.094,[0x38606a,0xb85835,0x927443,ivory,0x455065,0x6a7c52][Math.floor(6*R())]);
   B(x+.214,v+h*.29,u,.017,.022,.086,i%2?brass:ivory)
 }
 block(x,z,.52,2.435,y-.812,y+.843)
}
C([-1.385,.834,-6.381],[-1.385,.86,-6.381],.276,0x633d2e,12);
ball(-1.394,.938,-6.377,.135,.113,.137,0x497f77,10);
C([-1.394,1.036,-6.377],[-1.394,1.062,-6.377],.083,0x315655,10);
C([-1.394,1.061,-6.377],[-1.394,1.084,-6.377],.027,brass,8);
C([-1.297,.925,-6.377],[-1.176,1.057,-6.377],.054,0x497f77,7,.027);
for(let s of D){
 let z=-6.38+s*.399;
 C([-1.39,.978,z],[-1.39,.984,z],.061,0x655b2a,10);
 B(-1.38,.48,-6.38+s*1.19,.505,.009,.528,0x8bb5a1)
}
C([-2.014,.837,-6.376],[-2.014,.862,-6.376],.207,ivory,12);
for(let i=0;i<4;i++)ball(-2.07+i*.046,.905,-6.304-.097*(i%2),.064,.058,.062,0xf59928,6);
// Study, arm lamp, stool, quilt and stair handrail.
B(-1.337,4.047,-7.984,.392,.055,.444,0x385572);
B(-1.337,4.083,-7.984,.367,.022,.421,ivory);
B(-1.337,4.105,-7.984,.391,.023,.448,0x598e83);
B(-1.346,4.123,-7.966,.311,.019,.146,ivory);
C([-.818,4.031,-8.25],[-.818,4.083,-8.25],.122,slate,10);
C([-.818,4.079,-8.25],[-.714,4.497,-8.25],.022,slate,6);
C([-.714,4.497,-8.25],[-.968,4.623,-8.25],.022,slate,6);
C([-.979,4.512,-8.25],[-.948,4.651,-8.25],.135,0x467664,9,.061);
C([-.979,4.498,-8.25],[-.977,4.513,-8.25],.12,lamp,9);
B(-1.441,3.688,-7.193,.511,.094,.498,wood);
B(-1.441,3.94,-6.976,.509,.298,.061,0xb66e41);
for(let s of D)for(let t of D)B(-1.441+s*.211,3.474,-7.193+t*.22,.053,.481,.062,oak);
B(1.471,3.445,-8.259,1.173,.102,1.413,0x6796a2);
for(let i=0;i<12;i++)B(1.471,3.501,-8.892+i*.115,1.139,.012,.032,i%3?0x96b8ad:ivory);
B(1.471,3.536,-8.926,1.172,.062,.169,ivory);
segment([3.528,1.248,-5.853],[3.528,3.975,-9.914],.065,.074,wood);
for(let j=0;j<5;j++)B(3.528,.941+j*.654,-5.873-j*.989,.068,.797,.071,oak);

// Airy balcony details, an ochre-coloured wind chime and red camellia planters.
for(let s of D){
  const x=s*1.556;
  B(x,3.806,-3.316,.801,.207,.241,clay);
  B(x,3.897,-3.313,.842,.052,.275,0xdd875a);
  B(x,3.927,-3.313,.801,.014,.221,0x694336);
  for(let side of D)B(x+.237*side,3.679,-3.394,.054,.053,.273,slate);
  for(let i=0;i<3;i++){
    let u=x+.234*(i-1);
    hedge(u,3.891,-3.301,.348,.566);
    for(let j=0;j<3;j++){
      const a=u+R()*.166-.08,b=4.081+R()*.129;
      ball(a,b,-3.217,.059,.053,.048,[0xff9788,0xff604a,0xf8dbc1][(j+i)%3],5)
    }
  }
}
C([1.359,5.317,-3.37],[1.359,5.887,-3.37],.005,0x57483b,4);
C([1.359,5.265,-3.37],[1.359,5.421,-3.37],.111,0x54a6a2,9,.054);
C([1.359,5.254,-3.37],[1.359,5.279,-3.37],.109,brass,9);
C([1.359,5.124,-3.37],[1.359,5.269,-3.37],.006,0x9d342a,4);
B(1.341,4.992,-3.362,.071,.311,.014,0xffae6b,-.348,0,-.119);
// Aerial, ceramic ridge ends, drain spouts, weather guards and a garden lattice.
C([2.869,6.739,-7.81],[2.869,8.673,-7.81],.023,slate,6);
B(2.869,8.532,-7.81,1.416,.032,.032,slate,-.237);
for(let j=0;j<6;j++)B(2.282+.241*j,8.553,-7.952+.058*j,.033,.027,.351+.08*j,slate,-.237);
for(let s of D){
  C([2.869,8.112,-7.81],[2.869+s*.719,7.149,-7.578],.011,slate,4);
  C([s*5.335,7.329,-7.286],[s*5.471,7.329,-7.286],.167,slate,10);
  C([s*5.471,7.329,-7.286],[s*5.487,7.329,-7.286],.115,slateLit,10);
  for(let j=0;j<8;j++)B(s*4.81,.991+.214*j,-2.021,.211,.033,.065,wood);
  // A narrow strip of groundcover and stepping stones follows each side wall.
  for(let j=0;j<14;j++){
    const x=s*(5.844+.046*Math.sin(j)),z=-1.789-j*.71;
    C([x,.021,z],[x,.072,z],.342+.032*R(),[0xbab8a2,0xaca995,0xc4c2ac][j%3],7).scale.z*=.86;
    hedge(s*6.827,.018,z,.699,.746)
  }
  B(s*5.267,.71,-9.719,.093,.858,.128,slateLit);
  B(s*5.311,1.329,-9.719,.218,.42,.344,0xb2bfb4);
  B(s*5.434,1.379,-9.719,.044,.105,.237,slate)
}
for(let x of [-6.1,-4,-2,2,4,6.1]){
 B(x,.644,-15.242,2.001,1.24,.113,0xb6b0a5);
 B(x,1.279,-15.242,2.077,.093,.195,slateLit);
 for(let side of D)S(x,.642,-15.242+.068*side,2.021,1.272,stone,side<0?pi:0);
 block(x,-15.242,2.001,.113,0,1.244);
 hedge(x,.04,-14.542,1.483,1.123)
}
// Clothes line tucked away in the back garden, clear of the east path.
for(let s of D){
 B(3.81+1.51*s,.179,-12.721,.318,.279,.416,0xa0a199);
 C([3.81+1.51*s,.241,-12.721],[3.81+1.51*s,1.842,-12.721],.042,0x637a78,6);
}
B(3.81,1.768,-12.721,3.37,.057,.058,0x758787);
for(let j=0;j<4;j++){
 let x=2.751+j*.683;
 B(x,1.357,-12.716,.582,.89,.067,[0xc6d8d4,0xffeed7,0x81abb6,0xe58576][j],0,.052);
 for(let y of [.986,1.042])B(x,y,-12.775,.58,.025,.092,j%2?0xae6943:0xf5e9d2);
 for(let s of D)B(x+s*.249,1.819,-12.72,.039,.094,.063,clay)
}
// Soft cast shadows under furniture. Flat, shaded wood fillets avoid alpha sorting.
for(let a of D)for(let t of D){
  B(-1.41+a*.878,.361,-6.381+t*.511,.186,.004,.162,0x8c8b5a);
  B(-1.69+a*.973,3.245,-8.1+t*.336,.164,.005,.166,0x77462c)
}
for(let s of D){
 B(-1.38,.364,-6.38+s*1.19,.689,.01,.672,0x787955);
 for(let d of D)B(-1.38+d*.26,.488,-6.38+s*1.19,.019,.015,.53,0x467977)
}
// Bamboo teapot handle and handles for the tea bowls.
for(let i=0;i<9;i++){
  let point=j=>[-1.394-.094-.152*Math.sin(j*pi/9),.954+.056*Math.cos(j*pi/9),-6.377];
  C(point(i),point(i+1),.014,brass,5)
}
for(let s of D){
 let z=-6.38+s*.399;
 C([-1.39,.837,z],[-1.39,.854,z],.103,0xb07647,11);
 C([-1.39,.942,z],[-1.39,.965,z],.075,0x488283,11)
}
// Study wall clock, constellation poster, pencil cup and a foldable alarm clock.
const clock=paint(128,128,(c,w,h,F,wash,dot)=>{
 dot('#734434',64,64,63);dot('#f6e8cb',64,64,58);
 c.translate(64,64);
 for(let j=0;j<12;j++){c.rotate(pi/6);F('#3a4147',-2,-52,4,9)}
 c.rotate(.84);F('#403932',-2,-42,4,47);c.rotate(-1.97);F('#403932',-3,-31,6,35);dot('#b95436',0,0,4)
});
clock.alphaTest=.59;
S(.064,5.227,-10.332,.543,.543,clock);
const poster=paint(224,256,(c,w,h,F,wash,dot)=>{
 wash('#172745','#5b9dc5');dot('#a6c4e5',112,115,91);dot('#283769',112,115,89);
 for(let i=0;i<281;i++){
   const d=87*Math.sqrt(R()),a=2*pi*R();
   dot('#fbffe2',112+d*Math.sin(a),115+d*Math.cos(a),.22+1.19*R())
 }
 c.strokeStyle='#f4e4ae';c.lineWidth=1.3;
 c.beginPath();
 for(let [x,y] of [[56,78],[78,78],[90,97],[101,112],[106,143],[143,147],[151,115]]){
   c.lineTo(x,y);dot('#fff3ae',x,y,3);c.moveTo(x,y)
 }
 c.stroke();F('#f3e1a9',24,221,177,2);F('#dde5ed',34,230,53,3);F('#dde5ed',137,230,55,3)
});
B(.063,4.394,-10.353,.83,.928,.048,birch);
S(.063,4.394,-10.316,.794,.89,poster);
C([-1.817,4.033,-8.246],[-1.817,4.197,-8.246],.076,0xab5937,10);
for(let j=0;j<6;j++)C([-1.817,4.141,-8.246],[-1.873+.024*j,4.301+.087*R(),-8.246-.022*(j%2)],.012,[brass,0xcc5464,oak,0x386286][j%4],5);
B(2.467,3.467,-9.627,.584,.482,.616,wood);
B(2.467,3.713,-9.627,.629,.053,.671,birch);
B(2.467,3.539,-9.301,.519,.19,.052,0xaf6f46);
ball(2.467,3.541,-9.246,.028,.027,.028,brass,6);
B(2.469,3.862,-9.449,.231,.239,.096,0x287979);
S(2.469,3.862,-9.388,.209,.209,clock);
for(let s of D)ball(2.468+.071*s,3.999,-9.448,.049,.049,.046,brass,6);
};

