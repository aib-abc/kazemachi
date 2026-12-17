// Small-scale street life, roof garden and the railway slope.
window.streetDetails=(id,k,tools)=>{
 const {box,block,tube,tree,sign,ground,ball,palette:p,sheet,root}=k,{fence,poles,wire,beach,street,lamp,tick}=tools;
 const T=THREE,pi=Math.PI,r=Land.rng(491713);
 let lampGlass=new T.MeshLambertMaterial({color:0xfff4d5,emissive:0xff965b});lampGlass.userData.washi=true;
 const iron=0x4d5b66,white=0xf2f0d6;
 // Coloured sprays of small flowers, leaves and blades of grass.
 let bloom=Land.tex(384,384,c=>{
   for(let i=0;i<150;i++){
    const x=15+r()*354,y=33+r()*276,H=384-y;
    c.lineWidth=2+r()*2;c.strokeStyle='#547c41';c.beginPath();c.moveTo(x,384);c.quadraticCurveTo(x+17,y+65,x,y);c.stroke();
    for(let j=0;j<6;j++){
     let u=x+8*Math.sin(j),v=y+H*j/6,s=j%2?1:-1;
     c.fillStyle=['#37715d','#49894e','#b3c54a','#73ad48','#64892e'][Math.floor(r()*5)];
     c.beginPath();c.moveTo(u,v);c.quadraticCurveTo(u+s*25,v-8,u+s*39,v-36);c.quadraticCurveTo(u+s*9,v-32,u,v);c.fill()
    }
    if(r()>.38)continue;
    c.fillStyle=['#fff8cf','#d1ceff','#ffe2ef','#fb7777','#f7d866'][i%5];
    for(let j=0;j<5;j++){let a=1.2566*j;c.beginPath();c.ellipse(x+Math.cos(a)*11,y+Math.sin(a)*11,9,6,a,0,2*pi);c.fill()}
    c.fillStyle='#ffc94c';c.beginPath();c.arc(x,y,5,0,2*pi);c.fill()
   }
 });
 let herbs=new T.MeshLambertMaterial({side:T.DoubleSide,map:bloom,alphaTest:.37});herbs.userData.foliage=1;
 function bushes(x,y,z,w,h,n=8,flowers=false){
   for(let i=0;i<n;i++){
    let a=i*2.39,s=(.83+r()*.33)*w,H=h*(.8+.35*r());
    sheet(x+Math.cos(a)*w*.26,y+H*.46,z+Math.sin(a)*w*.236,s,H,flowers&&i%4===1?herbs:i%3?p.green:p.pine,a,-.36-r()*.42)
   }
   if(flowers)sheet(x,y+h*.34,z+.37*w,w,.75*h,herbs,0,-.31)
 }
 function pot(x,y,z,a){
  tube([x,y,z],[x,y+.326*a,z],.156*a,0xa96245,9,.218*a);
  tube([x,y+.293*a,z],[x,y+.359*a,z],.228*a,0xde9571,10);
  tube([x,y+.358*a,z],[x,y+.371*a,z],.201*a,0x574031,9);
  bushes(x,y+.337*a,z,.529*a,.665*a,7,true)
 }
 function soda(x,y,z,c=0xb22f36){
  box(x,y+.948,z,1.18,1.9,.814,c);block(x,z,1.17,.805,y,y+1.91);
  box(x,y+1.367,z+.415,1.093,.885,.058,0x303a45);
  box(x,y+1.372,z+.446,1.047,.86,.028,lampGlass);
  for(let j=0;j<3;j++){
   for(let i=0;i<9;i++){
    let X=x-.449+i*.112,Y=y+1.676-.271*j;
    let v=[0x2593a0,0xdb3828,0xe4c058,0x5c8c41,0x3986bd,0xcd687d,0x2f6271][(i+4*j)%7];
    tube([X,Y-.083,z+.488],[X,Y+.07,z+.488],.038,v,7);
    box(X,Y+.01,z+.524,.062,.039,.012,0xf4e6c7);
    box(X,Y-.114,z+.495,.056,.028,.012,0x37799f)
   }
   box(x,y+1.581-.271*j,z+.476,1.061,.04,.123,white)
  }
  box(x+.335,y+.616,z+.447,.321,.436,.113,iron);box(x+.329,y+.724,z+.531,.207,.119,.06,0x54a39a);
  box(x-.056,y+.274,z+.422,.91,.22,.044,0x372f39);
  sign(x-.202,y+.668,z+.419,'風 の 水',.641,.26,'#f5f3e5','#266696')
 }
 function bench(x,y,z,w=2.56){
  for(let l of [-1,1]){
   box(x+l*w*.392,y+.214,z,.084,.446,.431,iron);
   box(x+l*w*.392,y+.497,z-.276,.069,.909,.068,iron)
  }
  for(let i=0;i<4;i++)box(x,y+.454,z-.225+.145*i,w,.071,.131,0xa87344);
  for(let j=0;j<3;j++)box(x,y+.637+j*.135,z-.276,w,.113,.065,0xba8451);
  block(x,z,w,.512,y,y+.51)
 }
 function roadMirror(x,y,z){
  tube([x,y,z],[x,y+3.46,z],.047,0xc75723,8);
  tube([x,y+3.35,z],[x,y+3.35,z+.15],.407,0xf0762a,24);
  tube([x,y+3.35,z+.155],[x,y+3.35,z+.171],.356,0x425361,24);
  ball(x,y+3.35,z+.165,.332,.332,.076,0xb5d4dc,14);
  sign(x,y+2.325,z+.056,'注意',.182,.543,'#f7efcb','#ab3529',0,true)
 }
 function bicycle(x,y,z){
  for(let a of [-1,1]){
   let xx=x+.545*a;
   for(let i=0;i<18;i++){
    let f=pi*i/9,pt=t=>[xx+.326*Math.cos(t),y+.339+.326*Math.sin(t),z];
    tube(pt(f),pt(f+pi/9),.023,0x29303c,5);
    if(i%2===0)tube([xx,y+.339,z],pt(f),.006,0xa2b7c0,3)
   }
   tube([xx,y+.339,z],[xx-a*.139,y+.876,z],.023,iron,6)
  }
  for(let [a,b] of [[[-.54,.347],[.13,.278]],[[.13,.278],[-.079,.797]],[[-.54,.347],[-.079,.797]],[[-.09,.745],[.437,.681]],[[.13,.278],[.437,.681]],[[.436,.681],[.33,1.017]]])tube([x+a[0],y+a[1],z],[x+b[0],y+b[1],z],.022,0x437982,6);
  box(x-.103,y+.842,z,.232,.059,.183,0x4d3530);box(x+.328,y+1.017,z,.027,.03,.48,iron);
  box(x+.649,y+.791,z,.298,.033,.362,iron);
  for(let i=0;i<5;i++)box(x+.649,y+.828+i*.041,z,.319,.014,.37,0x748088)
 }
 function drainage(x,y,z){
  box(x,y+.012,z,.415,.027,.726,0x373d44);
  for(let i=0;i<11;i++)box(x,y+.032,z+.321-i*.064,.412,.018,.026,0x8e9194)
 }
 if(id==='coast'){
   // Entwined gardens frame the open view without blocking the crossing.
   for(let s of [-1,1]){
     let X=s*4.55;
     for(let j=0;j<15;j++){
      let z=9.683+j*1.033;
      box(X,3.345,z,.244,.38,1.038,p.wall);box(X,3.558,z,.306,.071,1.042,0x606e75);
      bushes(X+s*.24,3.555,z,1.31,.819+r()*.453,9,j%2===0);
      for(let a of [-1,1])sheet(X-s*.2,3.553-r()*.27,z+a*.24,.816,.978+r()*.4,p.green,pi*.5+a*.198,-.076);
      let h=beach(z);
      box(s*3.953,h+.048,z,.388,.131,1.131,p.stone,0,-.191);
      box(s*3.664,h+.012,z,.131,.032,1.128,iron,0,-.19);
      if(j%3===1)for(let l=-5;l<6;l++)box(s*3.667,h+.052+.014*l,z+l*.069,.115,.013,.033,0xcacabb);
      if(j<8)sheet(s*4.306,h+.157,z,.941,.411+r()*.17,herbs,s*pi/2,-.29)
     }
     for(let i=0;i<6;i++){
      let x=s*(4.98+i*.891);
      box(x,3.353,9.135,.894,.374,.287,p.wall);
      bushes(x,3.59,9.29,1.335,.906,9,true)
     }
     for(let j=0;j<9;j++)tree(s*(6.715+r()*1.06),3.37,10.34+j*1.769,4.29+r()*2.441,j===0&&s===-1?'pink':'green');
     for(let j=0;j<6;j++){
      let z=7.811+j*1.453,y=beach(z);
      tube([s*3.872,y,z],[s*3.872,y+.691,z],.04,white,7);
      if(j)for(let v of [.65,.304])tube([s*3.872,y+v,z],[s*3.872,y+v-.285,z-1.453],.035,white)
     }
     // Mechanical gates, warning lamps and the yellow lines at the crossing.
     box(s*3.61,1.91,1.98,.64,.868,.542,iron);
     for(let j=0;j<12;j++)box(s*(3.531-j*.036),2.492+j*.226,1.948,.105,.237,.077,j%2?0xf6c531:0x2a3041,0,0,s*.149);
     box(s*3.136,4.112,2.252,.96,.101,.397,0x414143);
     sign(s*3.15,2.835,2.322,'踏切',.259,.51,'#f7d131','#222231',0,true);
     for(let j=0;j<14;j++)box(s*(4.11+j*.383),1.453,5.2,.235,.019,2.171,0xe8dfcc);
     for(let i=0;i<32;i++){
       let x=s*(9.83+r()*113),z=-8.361-r()*5.72;
       ball(x,beach(z)-.18,z,.41+r()*.77,.373+r()*.44,.651+r()*.431,0x9c9382,7);
       if(i%2)bushes(x,beach(z)+.2,z,1.63,.844,7)
     }
   }
   poles(-4.69,7.295,0,17,8,(_,z)=>beach(z));
   for(let j=0;j<5;j++)wire([-4.62,7.59+j*.132,7.53],[8,10.509+j*.263,13.71],.017,.523);
   sign(-4.673,5.522,7.467,'汐見坂',.351,1.38,'#285b86','#ffffff',0,true);
   roadMirror(4.711,1.43,7.35);
   for(let s of [-1,1])for(let j=0;j<16;j++)box(s*(.151+j*.22),1.465,6.06,.212,.012,.312,0xf1ecdd);
   for(let i=0;i<3;i++)box(0,1.463,2.293+i*.442,4.6,.016,.159,0xe5db9c);
   bicycle(7.18,1.44,7.588);soda(-8.89,1.426,7.343,0x206fa4);
   for(let j=0;j<3;j++)pot(-6.21-j*.474,1.413,7.457,.83+r()*.52)
 }
 if(id==='city'){
   // A quiet pocket of green reaching over the city.
   for(let j=0;j<7;j++){
    let x=-8+j*2.67;box(x,24.654,-7.76,2.548,.086,2.28,p.stone);
    for(let u=-1;u<=1;u++){
      bushes(x+u*.764,24.713,-7.143,.88,.617+r()*.251,9,true);
      bushes(x+u*.732,24.701,-8.331,1.13,.822,8)
    }
    for(let u=0;u<6;u++)box(x+(u-2.5)*.401,24.377,-6.656,.375,.459,.058,p.cedar)
   }
   for(let i=0;i<3;i++)bench(-8+i*6.361,24.134,-5.531,2.81);
   for(let j=0;j<11;j++)pot(8.335,24.13,-4.81+j*1.234,1.38+r()*.83);
   for(let i of [-1,1]){
    for(let j=0;j<=120;j++)box(i*10.985,24.739,-10.3+j*.171,.037,1.12,.019,iron);
    for(let j=0;j<=114;j++)box(-11+j*.192,24.739,i*10.33,.021,1.12,.029,iron)
   }
   for(let x of [-9.645,9.645]){
    tube([x,24.12,-5.608],[x,29.18,-5.608],.058,iron);
    tube([x,24.12,5.13],[x,29.46,5.13],.054,iron);
    for(let z of [-5.608,5.13]){
     let y=z<0?29.15:29.41;
     if(x<0)wire([x,y,z],[-x,y,z],.019,1.39);
     if(x<0)for(let j=0;j<23;j++){
      let f=(j+.35)/23,H=y-1.39*4*f*(1-f),xx=x*(1-2*f);
      box(xx,H-.088,z,.057,.168,.052,iron);ball(xx,H-.24,z,.079,.113,.079,lampGlass)
     }
    }
   }
   // Vents and insulated pipes on the two service units.
   for(let i of [-1,1]){
    let x=i*4.946,z=-i*3.018,w=i>0?2.11:1.71,y=i>0?24.817:24.402,d=i>0?1.151:.722;
    box(x,y,z+d,w*.738,i>0?1.13:.51,.064,iron);
    for(let j=0;j<11;j++)box(x,y+(j-5)*(i>0?.096:.043),z+d+.061,w*.688,.023,.041,0xd6d7ce);
    for(let u of [-1,1])box(x+u*w*.437,y,z+d+.016,.039,i>0?1.426:.668,.041,white);
    for(let j=0;j<3;j++)tube([x+i*w*.391,24.19,z+j*.167],[i*10.662,24.19,z+j*.167],.068,0x808890,8);
    sign(x,y+.146,z+d+.095,'室 外 機',.427,.137,'#344455','#e2f2ea')
   }
   for(let s of [-1,1]){
    for(let j=0;j<6;j++){
     let x=s*23,z=-32+j*12;
     ground(x,.025,z,2.76,11.926,p.stone,3.1);
     drainage(x-.957*s,.027,z+2);bushes(x,.061,z,.871,.773,10,true);
     if(j%2===1){bench(x,.056,z+1.496,1.68);lamp(x,2.79+z,5)}
    }
    for(let j=0;j<4;j++){
      let z=-25+j*18;
      sign(s*24.993,7.362,z,(['音楽館','風見画廊','カラオケ','星河ビル'])[j],1.19,7.47,['#226b79','#972a41','#e9702c','#4b5581'][j],'#fffbdf',-s*pi/2,true);
      tube([s*24.98,3.1,z],[s*24.98,11.46,z],.09,iron,6)
    }
   }
   for(let i=0;i<3;i++){soda(-5.22+i*1.457,.02,11.06,i===0?0xc83737:i===1?0x3476a2:0xeeeeeb);bicycle(5.38-i*.63,.016,11.46+i*.485)}
   poles(-21.133,-113,0,18.95,12);
   street(0,46,306,7.63);poles(-139.75,48.77,18.55,0,16);
   sign(0,4.084,10.926,'晴 空　／　展望テラス',8.769,1.226,'#156580','#fffdf4');
   for(let j=0;j<13;j++)tree(-72+j*12.69,.02,-53.996,5.121+r()*3.85,j%4?'green':'pink');
   for(let i=0;i<9;i++)for(let side of [-1,1]){
    let x=side*(1.317+i*2.76);
    if(i>0)ground(x,.016,-25,2.75,4.37,p.stone,3.2)
   }
 }
 if(id==='town'){
   let signs=['駄菓子','氷','珈琲','夏まつり'];
   for(let j=0;j<4;j++){
    let x=[-13,-2,24,35][j];
    soda(x-2.28,.02,31.007,j%2?0xb52d38:0x2a6891);bicycle(x+2.027,.024,30.4);
    for(let a of [-1,1])pot(x+a*1.155,.028,31.041,1.07+r()*.55);
    tube([x+3.845,.03,30.522],[x+3.845,3.04,30.522],.034,iron);
    sign(x+3.388,1.968,30.538,signs[j],.837,1.946,['#b24236','#1b84ac','#66382f','#d08534'][j],'#fff6d5',0,true)
   }
   for(let j=0;j<6;j++){
    for(let i=0;i<6;i++)bushes(-7.53+j*3.216+i*.474,.05,10.55,.97,.682+r()*.55,8,j%2===0);
    tree(-7.54+j*3.076,.037,11.66,4.716+r()*1.26,j%3?'green':'pink')
   }
   poles(-75,28.648,17,0,11);
   for(let i of [-1,1])for(let j=0;j<3;j++){pot(i*(1.84+j*.49),.021,2.973,.917+r()*.56);drainage(i*4.75,.012,4.088)}
   roadMirror(-8.035,.05,2.627);bicycle(6.184,.038,2.981);bench(23.17,.042,-14);
   for(let j=0;j<8;j++)tree(27.63,.045,-16.18+j*2.38,5.54+r()*1.441,j%2?'green':'pink');
   fence(14.31,1.91,18.5,1.91,.05,1.02,0x558065);fence(20.6,1.91,28.32,1.91,.05,1.02,0x558065);
   sign(16.736,1.18,2.001,'あさぎり児童公園',2.57,.622,'#2b7360','#fffbe2');
   for(let j=0;j<9;j++)bushes(22.16+j*.688,.045,1.91,.965,.701,7,true);
 }
 if(id==='steps'){
  for(let a of [-1,1]){
   for(let i=0;i<12;i++)bushes(a*(3.1+r()),-.04,40+i*1.421,1.747,1.159,9,i%4===0);
   for(let j=0;j<6;j++)lamp(a*2.81,42.61+j*3.55,2.53);
   bicycle(a*10.197,-.02,-22.97)
  }
  for(let j=0;j<6;j++)bushes(-4.61-j*.551,7.786,-.86,1.2,.9+r()*.31,8,true);
  for(let j=0;j<10;j++)bushes(-4.217-j*.411,7.789,4.798,1.605,1.212,9,true);
  bench(-6.402,7.81,3.68);soda(4.667,-.032,-51.101);
  for(let j=0;j<8;j++)tree(-10.89+j*3.127,-.038,-51.99,6.65+r()*3.2,j%3?'green':'pink')
 }
};
