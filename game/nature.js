// 風見町 • 雨音庭園 / 水鏡湖
// Deterministic terrain, local architecture, planted paths and water. Units are metres.
(function(){
'use strict';
window.natureWorld=function(id,kit){
 const {root,box,tube,ball,tree,house,block}=kit,T=kit.THREE||window.THREE;
 const lake=id==='lake', W=.23,F=.64,PI=Math.PI, TAU=2*PI;
 const {sin,cos,sqrt,abs,max,min,hypot,atan2,floor}=Math;
 const clamp=t=>max(0,min(1,t)),s=t=>(t=clamp(t),t*t*(3-2*t)),step=(a,b,t)=>s((t-a)/(b-a)),mix=(a,b,t)=>a+(b-a)*t;
 let randomSeed=lake?442:83644;
 const rnd=()=>((randomSeed=Math.imul(randomSeed,1664525)+1013904223>>>0)/4294967296);
 const pick=a=>a[floor(rnd()*a.length)], R=(a,b)=>mix(a,b,rnd());
 const live=m=>{m.userData.live=true;root.add(m);return m};
 const xy=(x,z)=>Math.max(abs(x),abs(z));
 const deck=[],anim=[];
 function deckBox(x,z,w,d,y){deck.push([x,z,w*.5,d*.5,y])}
 const green=lake?[0x497759,0x1f574e,0x658753,0x95af51]:[0x78a543,0x4a8a46,0x267456,0xb7c94a];
 const darkWood=0x4d302e,wood=0x925b38,tile=0x334656,trim=0x252d3c,brass=0xeaa654;
 // A single baked ground-colour map carries shaded edges, tree shadows, roads and gardens.
 function canvas(n){
  let c=document.createElement('canvas');c.width=c.height=n;return c.getContext('2d',{alpha:false})
 }
 function tex(ctx,raw=false){
  let m=new T.CanvasTexture(ctx.canvas);
  m.colorSpace=raw?T.NoColorSpace:T.SRGBColorSpace;
  m.anisotropy=raw?1:4;return m
 }
 let lawn=canvas(2048),proxy=canvas(512);
 for(const c of [lawn,proxy]) c.setTransform(c.canvas.width/310,0,0,c.canvas.height/310,c.canvas.width/2,c.canvas.height/2);
 function disk(c,x,z,r,h,color,a=0){
  c.fillStyle=color;c.beginPath();c.ellipse(x,z,r,h,a,0,TAU);c.fill()
 }
 function strip(points,w,col,loop=false,stroke=true){
  lawn.beginPath();for(let p of points) lawn.lineTo(...p);
  if(loop)lawn.closePath();
  if(stroke){lawn.lineWidth=w;lawn.lineJoin='round';lawn.lineCap='round';lawn.strokeStyle=col;lawn.stroke()}
  else {lawn.fillStyle=col;lawn.fill()}
 }
 function shadow(x,z,rx,rz=rx,k=.38,a=0){
  lawn.save();lawn.translate(x,z);lawn.rotate(a);lawn.scale(rx,rz);
  const g=lawn.createRadialGradient(0,0,.03,0,0,1);g.addColorStop(0,'rgba(6,29,50,'+k+')');g.addColorStop(.58,'rgba(10,32,53,'+k*.57+')');g.addColorStop(1,'rgba(12,40,69,0)');
  lawn.fillStyle=g;lawn.fillRect(-1,-1,2,2);lawn.restore()
 }
 function blot(x,z,rx,rz,ht,color){
  const c=new T.Color(color).convertLinearToSRGB();
  disk(proxy,x,z,rx,rz,'rgb('+Math.round(clamp(ht/36)*255)+','+Math.round(c.r*255)+','+Math.round(c.g*255)+')')
 }
 // Low-cost batches for tile roofs, leaves and folded flowers. No per-leaf scene nodes.
 const pos=[],cols=[],uv=[],ix=[],col=new T.Color();
 function face(c,a,b,d,e,shade=1){
  col.set(c).multiplyScalar(shade);let n=pos.length/3;
  pos.push(...a,...b,...d);uv.push(0,0,1,0,1,1);ix.push(n,n+1,n+2);
  if(e){pos.push(...e);uv.push(0,1);ix.push(n,n+2,n+3)}
  for(let j=0;j<(e?4:3);j++)cols.push(col.r,col.g,col.b)
 }
 function meshFromBuffers(p,colors,u,index,m,name){
  const g=new T.BufferGeometry();
  for(const [k,a,stride] of [['position',p,3],['color',colors,3],['uv',u,2]]) if(a)g.setAttribute(k,new T.Float32BufferAttribute(a,stride));
  g.setIndex(index);g.computeVertexNormals();g.computeBoundingSphere();
  const o=live(new T.Mesh(g,m));o.name=name;o.receiveShadow=true;return o
 }
 // Layered terrain returns to zero outside the planting zone. All bridges share their surface with ground().
 const ponds=(x,z)=>{
  const p=hypot((x-1)*.73,z)-29.3+1.65*sin(x*.2+z*.114)+1.05*cos(.26*z-x*.12);
  const a=hypot((x+40)*.84,z+15)-15.8+1.44*cos(z*.28+x*.25);
  const b=hypot((x-38)*1.13,z-12)-14.5+1.28*sin(z*.35+x*.17);
  const inner=10.6-hypot((x-8)*.9,z+3)+.5*sin(x*.53);
  return max(inner,min(p,a,b))
 };
 const bay=(x,z)=>{
  const norm=hypot((x+.6)*.707,(z+52)*1.083)-61.6;
  const ripple=sin(.121*x+z*.109)*2.4+1.37*sin(.205*x-.267*z);
  const pier=step(39,15,abs(x))*step(-16,0,z);
  return max(mix(norm+ripple,z-4,pier),9-hypot((x+47)*1.43,z+58))
 };
 const volume=lake?bay:ponds;
 const stairs=z=>F+17.82*clamp((z-34)/39.6);
 function height(x,z){
  const border=step(140,118,xy(x,z));if(!border)return 0;
  const shore=volume(x,z);
  let h=mix(-1.5,F,step(-3.6,1.7,shore));
  if(lake){
   const ridge=step(85,112,abs(x))*.76+step(-97,-123,z)*1.14+step(97,127,z)*.57;
   const contour=15+6*cos(.061*x+.042*z)+2.2*sin(.117*x-.053*z)+2.96*sin(.062*x+.075*z)+.86*sin(.32*x+.17*z);
   h+=step(.1,18,shore)*ridge*contour;
   h+=17.82*step(34,73.6,z)*step(51,17,abs(x))*step(117,97,z);
   h=mix(h,stairs(z)-.086,step(13,2.75,abs(x))*step(31,34,z)*step(77,73,z));
   if(abs(z-25)<.61&&x< -5.9&&x> -76.1)h-=.56; if(z< -29)h+=step(.4,6,shore)*step(18,1,hypot(x+47,z+58))*3.7
  }else{
   h+=step(7,24,shore)*step(62,14,abs(x+34))*(3.6+1.3*sin(z*.14)+1.62*cos(x*.1)+1.27*sin(x*.14+z*.128));
   h+=step(48,82,-x)*step(46,22,abs(z-38))*(7.4+2.05*sin(.2*x+.11*z)+1.97*cos(.23*z+.065*x));
   h=mix(h,F,step(13.61,7.31,abs(x+41))*step(9.51,4.8,abs(z+41.3)));
   h*=1-.05*step(74,104,z)
  }
  return h*border
 }
 // Match the terrain's triangles even on a steep bank.
 const xs=[],zs=[];
 function axis(arr,dist){
  for(let v=-155;v<155;v+=dist(v))arr.push(v);arr.push(155);
  for(let edge of [-140,140])if(!arr.includes(edge))arr.push(edge);arr.sort((a,b)=>a-b)
 }
 axis(xs,x=>lake?(x<-95||x>=95?4:2):(x< -58||x>=53?5:1));
 axis(zs,z=>lake?(z< -115||z>60?4:2):(z< -41||z>=38?5:1));
 const nx=xs.length,nz=zs.length,grid=new Float32Array(nx*nz);
 for(let j=0;j<nz;j++)for(let i=0;i<nx;i++)grid[j*nx+i]=height(xs[i],zs[j]);
 function indexOf(arr,v){
  let a=0,b=arr.length-1;while(b-a>1){let m=(a+b)>>1;if(v>=arr[m])a=m;else b=m}return a
 }
 function terrain(x,z){
  if(xy(x,z)>=155)return 0;
  const i=indexOf(xs,x),j=indexOf(zs,z),k=j*nx+i,u=(x-xs[i])/(xs[i+1]-xs[i]),v=(z-zs[j])/(zs[j+1]-zs[j]);
  return u+v<1 ? (1-u-v)*grid[k]+u*grid[k+1]+v*grid[k+nx] : (u+v-1)*grid[k+nx+1]+(1-u)*grid[k+nx]+(1-v)*grid[k+1]
 }
 function ground(x,z){
  let h=terrain(x,z);
  if(h<W&&volume(x,z)<4)h=W;
  for(const [a,b,u,v,y] of deck)if(abs(x-a)<u&&abs(z-b)<v)h=max(h,typeof y==='number'?y:y(x,z));
  return h
 }
 function landscape(){
  lawn.fillStyle=lake?'#90af57':'#669744';lawn.fillRect(-155,-155,310,310);
  proxy.fillStyle='rgb(0,0,0)';proxy.fillRect(-155,-155,310,310);
  for(let i=0;i<6800;i++){
   const x=R(-155,155),z=R(-155,155),r=R(.35,7);
   disk(lawn,x,z,r,r*R(.4,1.32),pick(['#30865542','#efd56524','#e6ef6733','#7db7523a','#0e60422b']),R(-3,3))
  }
  for(let i=0;i<6400;i++){
   const x=R(-109,109),z=R(-118,65),dist=volume(x,z);
   if(abs(dist)<4.1)disk(lawn,x,z,R(.4,1.4),R(.6,1.6),pick(['#2d655759','#6b7c355f','#33593865','#acb95b45']))
  }
 }
 function finishLand(){
  let p=[],u=[],colors=[],index=[];
  for(let j=0;j<nz;j++) for(let i=0;i<nx;i++){
   const x=xs[i],z=zs[j],k=j*nx+i,h=grid[k];p.push(x,h,z);u.push(.5+x/310,.5-z/310);
   const steep=clamp((h-3)*.065)*step(65,97,xy(x,z));
   colors.push(1-.73*steep,1-.57*steep,1-.06*steep);
   if(j<nz-1&&i<nx-1)index.push(k,k+nx,k+1,k+1,k+nx,k+nx+1)
  }
  const m=new T.MeshLambertMaterial({map:tex(lawn),vertexColors:true});m.userData.maps=[relief];
  meshFromBuffers(p,colors,u,index,m,'Hills and footpaths');
  const g=new T.PlaneGeometry(lake?200:137,lake?142:103);g.rotateX(-PI*.5);
  const reflection=tex(proxy,true);
  const uniforms={value:0};
  const m2=new T.MeshLambertMaterial({map:reflection,color:0xffffff});
  m2.customProgramCacheKey=()=>'water-ink-'+id;
  m2.onBeforeCompile=sh=>{
   sh.uniforms.waveTime=uniforms;sh.uniforms.rippleMap={value:relief};
   sh.vertexShader='varying vec3 lakePoint;\n'+sh.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nlakePoint=(modelMatrix*vec4(transformed,1.)).xyz;');
   sh.fragmentShader='varying vec3 lakePoint;uniform float waveTime; uniform sampler2D rippleMap;\n'+sh.fragmentShader.replace('#include <map_fragment>',`
    vec3 eye=normalize(lakePoint-cameraPosition);
    float t=waveTime;
    vec2 s=lakePoint.xz;
    vec3 channels=texture2D(rippleMap,s*vec2(.007,.033)+t*vec2(.00034,.00079)).rgb-.5;
    float splay=texture2D(rippleMap,s*.0041-t*vec2(.00014,.00021)).r;
    float n=sin(s.x*2.56-s.y*5.83+t*.83+5.*splay)*(.44-.28*splay)+.17*sin(s.y*18.1+s.x*.54-t*2.53)+.22*sin(s.y*26.37+s.x*1.51+t*3.1)+dot(channels,vec3(1.57,1.14,.66));
    float v=clamp(abs(eye.y),.002,1.);
    vec2 dir=eye.xz/max(.001,length(eye.xz));
    vec2 lens=s+.18*n*dir;
    vec3 skyTint=mix(vec3(.168,.395,.518),vec3(.49,.794,.90),1.-v);
    vec3 hue=skyTint;
    float trace=0.;
    for(int j=0;j<8;j++){
      float f=1.+float(j);
      float d=f*f*(.95-.66*v);
      vec2 P=lens+dir*d*(1.+.1*n);
      vec3 a=texture2D(map,vec2(.5,.5)+P*vec2(.003225807,-.003225807)).rgb;
      float hit=smoothstep(-.02,.043,a.r-d*v/(36.*max(.12,length(eye.xz))))*(1.-trace)*step(.01,a.r);
      hue=mix(hue,vec3(a.g*a.g,a.b*a.b,.104+.22*a.b),hit*.93);
      trace+=hit;
    }
    float gloss=pow(1.-v,2.);
    vec3 base=mix(${lake?'vec3(.017,.24,.326)':'vec3(.015,.212,.167)'},hue,.53+.35*gloss);
    vec2 rTile=s*.676;
    vec2 center=texture2D(rippleMap,(floor(rTile)+.5)/512.).gb*.28;
    float cycle=fract(t*.47+center.x*9.16+center.y*4.31);
    float dc=length(fract(rTile)-.34-center)-.268*cycle;
    float rings=(1.-smoothstep(.001,.008,abs(dc))+.57*(1.-smoothstep(.001,.006,abs(dc+.043))))*sin(cycle*3.1416)*smoothstep(.12,.7,v);
    base+=vec3(.15,.207,.204)*rings;
    float glint=smoothstep(1.27,1.52,n)*(.42+.66*gloss)*(.17+1.39*splay);
    diffuseColor.rgb=base*(.93+.077*n)+glint*vec3(.79,.88,.87);`)
  };
  const pond=live(new T.Mesh(g,m2));pond.receiveShadow=true;pond.position.set(0,W,lake?-51:-2);pond.name='Rippling basin';anim.push((dt,t)=>{uniforms.value=t});
  if(ix.length){
   const mat=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
   let m=meshFromBuffers(pos,cols,uv,ix,mat,'Eaves, foliage and hand-set stone');m.castShadow=true
  }
 }
 function plant(x,z,h,type='green',w=1){
  const y=terrain(x,z);tree(x,y,z,h,type,w);
  shadow(x+h*.15,z+h*.102,h*.54*w,h*.38*w,.51,.31);shadow(x,z,h*.163,h*.13,.7);
  blot(x,z,h*.32*w,h*.33*w,h+y,type==='pink'?0xf5acbb:pick(green))
 }
 function stone(x,y,z,w,h,d,c=0x75867c,n=6,cap=.67){
  // A worn top flanked by a chipped bevel.
  let prev=0,a=R(0,2.37);
  for(let j=0;j<=n;j++){
   const b=a+j*TAU/n,r=1+.047*sin(4*b)+.049*cos(b*3)+.039*sin(b*7);
   const top=[x+w*cap*r*cos(b),y+h,z+d*cap*r*sin(b)],btm=[x+w*r*cos(b),y,z+d*r*sin(b)];
   const rim=[x+w*cap*1.031*r*cos(b),y+h-min(.026,h*.194),z+d*cap*1.031*r*sin(b)];
   if(prev){
    if(n>10){face(c,prev[0],top,rim,prev[2],1.42+.13*sin(b*3));face(c,prev[2],rim,btm,prev[1],.65+.19*cos(b))}
    else face(c,prev[0],top,btm,prev[1],.79+.19*cos(b));
    face(c,[x,y+h,z],top,prev[0],null,1.18)
   }
   prev=[top,btm,rim]
  }
 }
 function rocky(x,z,r){
  const y=terrain(x,z);shadow(x,z,1.52*r,r);
  stone(x,y-.22*r,z,r,r*R(.53,1.3),.79*r,pick([0x61756c,0x536c6e,0x6d7a7b,0x8d9274]),6,R(.31,.79));
  blot(x,z,r*.86,r*.86,y+r,0x52675a)
 }
 landscape();

 // Timber joinery and folded hip roofs.
 function tileRoof(x,y,z,w,d,h,c=tile,simple=false){
  const rx=w*.5,rz=d*.5,rr=max(.11,rx-rz*.94);
  const ridge=0x4f6974;
  function drawFace(a,b,p,q,turn){
   const pt=(u,v)=>{const r=2*u-1;
    return [x+mix(mix(a[0],b[0],u),mix(p[0],q[0],u),v),y+h*(.65*v+.35*v*v)+.19*r*r*(1.-v),z+mix(mix(a[1],b[1],u),mix(p[1],q[1],u),v)]};
   const count=simple?4:Math.ceil((turn?d:w)*3.95);
   for(let i=0;i<count;i++){
    const u=i/count,v=(i+1)/count,mod=R(.88,1.11);
    const rows=simple?1:4;
    for(let j=0;j<rows;j++){
     let j0=j/rows,j1=(j+1)/rows;
     face(c,pt(u,j0),pt(v,j0),pt(v,j1),pt(u,j1),mod);
     if(!simple){
      let p0=pt(u,j0),p1=pt(u,j1);
      p0[1]+=.031;p1[1]+=.031;
      face(ridge,p0,pt(u+.14/count,j0),pt(u+.14/count,j1),p1,mod)
     }
    }
    let lo=pt(u,0),hi=pt(v,0),bot=p=>[p[0],p[1]-.146,p[2]];
    face(trim,lo,hi,bot(hi),bot(lo));
    let under=p=>[mix(p[0],x,.19),p[1]-.087,mix(p[2],z,.19)];
    face(wood,bot(lo),bot(hi),under(hi),under(lo),.55);
    if(i%3===0&&!simple)tube(bot(lo),under(lo),.048,0x976144,4)
   }
   let tail=pt(.005,.04);
   tube(tail,pt(.001,1.013),.084,ridge,6)
  }
  const a=[-rx,-rz],b=[rx,-rz],c0=[rx,rz],d0=[-rx,rz],p=[-rr,0],q=[rr,0];
  drawFace(a,b,p,q);drawFace(b,c0,q,q,true);drawFace(c0,d0,q,p);drawFace(d0,a,p,p,true);
  box(x,y+.11,z,w*.845,.22,d*.842,0x493434);
  box(x,y+h+.054,z,2*rr+.13,.236,.284,trim);
  tube([x-rr-.21,y+h+.185,z],[x+rr+.21,y+h+.185,z],.12,ridge);
  for(const side of [-1,1])box(x+side*(rr+.1),y+h+.196,z,.146,.36,.315,c,0,0,-side*.164);
  blot(x,z,w*.48,d*.45,y+h,c)
 }
 function platform(x,y,z,w,d,c){
  const n=Math.ceil(d/.27);
  box(x,y-.178,z,w,.266,d,c);
  for(let i=0;i<n;i++)box(x,y-.031,z+(i-n*.5+.5)*d/n,w+.08,.062,d/n-.008,pick(planks));
  deckBox(x,z,w+.08,d,y);shadow(x,z,w*.79,d*.83,.58);
  for(let dx of [-1,1])for(let dz of [-1,1])box(x+dx*(w*.5-.23),y-1.66,z+dz*(d*.5-.22),.25,3,.25,darkWood)
 }
 function screen(x,y,z,w,h,rot=0,paper=0xf8e4bd){
  const part=(u,v,o,a,b,k,c)=>box(x+u*cos(rot)+o*sin(rot),y+v,z-u*sin(rot)+o*cos(rot),a,b,k,c,rot);
  part(0,h*.5,0,w,h,.083,paper);
  let cols=Math.ceil(w/.31);
  for(let j=0;j<=cols;j++)part((j/cols-.5)*w,h*.5,0,j%4?.028:.056,h,.121,wood);
  for(let j=0;j<=5;j++)part(0,j*h/5,0,w,.033,.119,wood)
 }
 function pavilion(x,z,y,w,d,open=true){
  const b=w/2-.63,e=d/2-.66,H=3.06;
  platform(x,y,z,w,d,darkWood);
  for(const direction of [-1,1]){
   for(let i=0;i<4;i++){
    const xx=x-b+b*2*i/3,zz=z+direction*e;
    box(xx,y+H*.5,zz,.202,H,.202,wood);
    box(xx,y+.061,zz,.298,.142,.298,trim);
    for(let n=0;n<3;n++)box(xx,y+H-.401+n*.136,zz,.36+.178*n,.11,.26+.152*n,n===1?wood:darkWood);
    block(xx,zz,.202,.202,y,y+H);
    if(i!==3&&(direction<0||!open)){
     if(i!==1||!open){
      const cx=xx+b/3;
      screen(cx,y+.29,zz,b*2/3-.196,2.161,0,i?0xf2dfc5:0xe5d3bc);
      box(cx,y+.135,zz,b*2/3,.288,.135,darkWood);
      block(cx,zz,b*2/3,.106,y,y+2.47)
     }
    }
   }
   box(x,y+H-.24,z+direction*e,w-.13,.115,.254,wood);
   box(x+direction*b,y+H-.24,z,.258,.116,d-.05,wood);
   box(x,y+H-.56,z+direction*e,w-.76,.083,.106,darkWood);
   if(open){
    let dx=x+direction*b;
    box(dx,y+.83,z,.087,.096,2*e,wood);
    for(let j=-6;j<=6;j++) box(dx,y+.408,z+j*.141*e,.045,.817,.043,darkWood);
    for(let j=0;j<4;j++)box(dx-.366*direction,y+.421,z+(j-1.5)*.266,.515,.105,e*1.46/4-.012,wood);
    box(dx-.366*direction,y+.198,z,.181,.41,1.36,darkWood)
   }else screen(x+direction*b,y+.23,z,e*2,2.195,PI/2);
  }
  if(!open)block(x,z,2*b,2*e,y,y+3);else block(x,z,w,d,y+3.07,y+3.26);
  for(let i=-5;i<=5;i++)box(x+i*b*.21,y+H-.066,z,.077,.139,d+.13,darkWood);
  tileRoof(x,y+H,z,w+1.56,d+1.3,1.54);
  // Paper lamps, iron caps and tassels.
  for(let i of [-1,1])paperLamp(x+i*b*.74,y+H-.885,z+e+.278,.225,0xffd39d);
  for (let i=1;i<=3;i++){
   const zz=z+d*.5+.306*i-.142,yy=y-.098*i;
   box(x,yy-.113,zz,2.64,.218,.314,planks[i%3]);
   deckBox(x,zz,2.64,.317,yy)
  }
 }
 function paperLamp(x,y,z,r,c=0xff6342){
  ball(x,y,z,r,r*1.38,r,c===0xff6342?vermilion:ivory,12);
  tube([x,y-r*1.548,z],[x,y-r*1.675,z],r*.196,brass,6,r*.119);
  tube([x,y-r*1.68,z],[x,y-r*2.17,z],r*.052,0xbe3019,6,r*.132);
  for(let sign of [-1,1])tube([x,y+sign*r*1.255,z],[x,y+sign*r*1.548,z],r*.537,trim,8);
  tube([x,y+r*1.386,z],[x,y+r*2.86,z],.011,trim,5)
 }
 function lantern(x,y,z,h=1.6,red=false){
  const stoneColor=red?0xba4025:0x778281;
  box(x,y+h*.057,z,.343*h,.11*h,.346*h,0x757e71);
  tube([x,y+.099*h,z],[x,y+.51*h,z],h*.091,stoneColor,7,h*.068);
  box(x,y+h*.505,z,.329*h,.066*h,.329*h,stoneColor);
  box(x,y+h*.546,z,.296*h,.022*h,.296*h,red?trim:0x8a8779);
  box(x,y+h*.781,z,.309*h,.031*h,.309*h,red?brass:0x53636a);
  if(!red){
   tube([x,y+.101*h,z],[x,y+.151*h,z],h*.128,0x737e73,8,h*.091);
   tube([x,y+.417*h,z],[x,y+.479*h,z],h*.088,0x7d897d,8,h*.157);
   tube([x,y+.192*h,z],[x,y+.224*h,z],h*.109,0x536367,8,h*.112)
  }
  box(x,y+h*.663,z,.193*h,.223*h,.193*h,amber);
  for(let i of [-1,1])for(let j of [-1,1])box(x+i*h*.098,y+h*.666,z+j*h*.098,.022*h,.255*h,.022*h,stoneColor);
  box(x,y+h*.806,z,.408*h,.054*h,.411*h,red?trim:stoneColor);
  tube([x,y+.812*h,z],[x,y+.964*h,z],h*.273,red?tile:0x758072,4,h*.054).rotation.y=PI/4;
  tube([x,y+.923*h,z],[x,y+.951*h,z],h*.084,red?trim:0x656d63,8,h*.079);
  ball(x,y+h*.996,z,h*.046,h*.06,h*.046,red?brass:0x7f896f,8);
  tube([x,y+1.036*h,z],[x,y+1.098*h,z],h*.032,red?brass:0x667c71,7,.006*h);
  if(!red&&x<64){
   for(let a=0;a<14;a++){
    let u=sin(a*2.4),v=cos(a*2.4);
    card(5,x+.135*h*u,y+.094*h,z+.155*h*v,.274*h,.247*h,a*2.4,.27,.38)
   }
  }
  shadow(x,z,.41*h)
 }
 function arch(x,z0,z1,rise,w,baseHeight,red){
  const n=Math.ceil((z1-z0)/.292),d=(z1-z0)/n;
  const at=t=>baseHeight+4*rise*t*(1-t),heightAt=z=>at(clamp((z-z0)/(z1-z0)));
  const c=red?0xad281d:darkWood,edge=red?0xd9462a:0x975534;
  for(let i=0;i<n;i++){
   const z=z0+d*(i+.5),u=at(i/n),v=at((i+1)/n),y=(u+v)*.5;
   let theta=-atan2(v-u,d),len=hypot(v-u,d);
   box(x,y-.055,z,w,.108,len-.009,pick(planks),0,theta);
   for(let s of [-1,1])box(x+s*(w*.5-.175),y-.286,z,.192,.461,len+.009,c,0,theta)
  }
  deckBox(x,(z0+z1)*.5,w,z1-z0,(xx,z)=>heightAt(z));
  const m=Math.ceil((z1-z0)/1.686);
  for(const sign of [-1,1]){
   const xx=x+sign*(w*.5-.136);
   for(let i=0;i<=m;i++){
    const a=mix(z0,z1,i/m),b=mix(z0,z1,(i+1)/m),y=heightAt(a);
    box(xx,y+.463,a,.156,1.17,.156,c);
    box(xx,y+1.024,a,.208,.135,.208,trim);
    ball(xx,y+1.145,a,.079,.093,.079,brass,7);
    box(xx,y+.933,a,.201,.034,.211,brass);
    box(xx,y+.127,a,.215,.249,.226,trim);
    if(i===0||i===m){
     tube([xx,y+1.16,a],[xx,y+1.27,a],.098,trim,8,.018);
     for(let k=0;k<3;k++)box(xx,y+.773-.144*k,a,.176,.044,.176,k===0?brass:trim)
    }
    if(i%3===0){
     box(xx,y*.5-.267,a,.235,y+.45,.235,darkWood);
     box(x,y-.278,a,w+.57,.206,.219,wood)
    }
    if(i===m)continue;
    const h=heightAt(b);
    for(let dy of [.14,.52,.922,1.001]){
     let rw=dy>.991?.061:dy>.8?.146:.074;
     box(xx,dy+(h+y)*.5,(a+b)*.5,rw,rw,hypot(b-a,h-y)+.04,dy>.991?0x702920:dy===.52?c:edge,0,-atan2(h-y,b-a))
    }
    for(let j=1;j<=4;j++)box(xx,.523+mix(y,h,j/5),mix(a,b,j/5),.047,.78,.047,c)
   }
  }
  blot(x,(z0+z1)/2,w*.56,(z1-z0)/2,rise+baseHeight+.79,c)
 }
 // A botanical atlas painted once per visit. Each card depicts one twig rather than a whole tree.
 function botanical(){
  let preserve=randomSeed;randomSeed=77813;
  const c=document.createElement('canvas');c.width=c.height=1536;
  const g=c.getContext('2d');
  function open(i){
   g.save();g.translate((i%3)*512+256,floor(i/3)*512+256);
   g.beginPath();g.rect(-249,-249,498,498);g.clip()
  }
  function line(x,y,u,v,col,w,a=0){
   g.strokeStyle=col;g.lineWidth=w;g.lineCap='round';
   g.beginPath();g.moveTo(x,y);g.quadraticCurveTo((x+u)*.5+a,(y+v)*.5,u,v);g.stroke()
  }
  const leafPairs=[
   ['#133c35','#1b5543'],['#155246','#19714e'],['#256346','#39864e'],['#38813c','#66a547'],
   ['#6da53f','#9ac546'],['#9fc242','#cbd75a'],['#acc444','#ebee82']
  ];
  function leaf(x,y,dx,dy,w,col){
   let h=hypot(dx,dy);
   g.save();g.translate(x,y);g.rotate(atan2(dy,dx));g.scale(h,w);g.transform(1,.07,0,1,0,0);
   for(let sign of [-1,1]){
    g.beginPath();g.moveTo(0,0);g.bezierCurveTo(.16,sign*1.41,.73,sign*.85,1,0);
    g.quadraticCurveTo(.41,.11,0,0);g.fillStyle=col[sign===1?0:1];g.fill();
   }
   g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(.41,.11,1,0);g.lineWidth=.027;g.strokeStyle='#d9fda579';g.stroke();
   for(let j=0;j<4;j++)for(let u of [-1,1]){
    let a=.127*j+.093;
    g.lineWidth=.017;g.beginPath();g.moveTo(a,.05);g.quadraticCurveTo(a+.132,.26*u,a+.207,.543*u);g.stroke()
   }
   g.restore()
  }
  function tuft(i){
   open(i);
   for(let j=0;j<13;j++){
    const th=j*2.4,L=R(134,195),x=sin(th)*L,y=cos(th)*L;
    line(0,199,x,y,'#304b32',6,x*.35);
    for(let l=0;l<24;l++){
     const v=R(.16,.98),u=x*v+R(-24,24),w=mix(168,y,v)+R(-21,21),t=atan2(y-145,x)+pick([-1,1])*R(.3,1.55);
     let size=R(21,46),brightness=clamp(.44-w*.0019+R(-.35,.36));
     let k=floor(brightness*6.92);
     leaf(u,w,cos(t)*size,sin(t)*size,R(.21,.52)*size,leafPairs[k])
    }
   }
   g.restore()
  }
  function bloom(i,palette,rose=false){
   open(i);
   const grad=g.createRadialGradient(-79,-98,3,0,0,172);
   grad.addColorStop(0,palette[3]);grad.addColorStop(.62,palette[1]);grad.addColorStop(1,palette[0]);
   disk(g,0,0,147,144,grad);
   for(let j=0;j<136;j++){
    let t=j*2.4,l=177*Math.sqrt(1-j/136),x=cos(t)*l,y=sin(t)*l,r=R(20,34);
    g.save();g.translate(x,y);g.rotate(t);g.scale(R(.71,1.07),1);
    let shade=clamp(.48-.0017*y-.0011*x+R(-.21,.22)),k=floor(3.99*shade);
    disk(g,1,4,r*1.17,r*1.18,'#231e4630');
    for(let p=0;p<(rose?5:4);p++){
     g.rotate(rose?TAU/5:PI/2);
     g.beginPath();g.moveTo(0,0);g.bezierCurveTo(-.72*r,-.51*r,-.71*r,-1.1*r,.007*r,-1.08*r);
     g.bezierCurveTo(.82*r,-1.1*r,.68*r,-.38*r,0,0);g.fillStyle=palette[min(4,k+floor(R(.1,1.57)))];g.fill();
     line(0,-r*.187,0,-r*.753,'#fff4f777',1.68)
    }
    disk(g,1,.3,r*.174,r*.174,rose?'#fec848':'#fff1cf');
    g.restore()
   }
   g.restore()
  }
  tuft(0);
  bloom(1,['#4f5294','#6a6cc7','#818eea','#b2bbfa','#e2ecff']);
  bloom(2,['#734491','#a359bd','#b386e6','#efc3f1','#ffecf8']);
  open(3);
  for(let j=0;j<187;j++){
   const x=R(-171,171),h=R(42,345*(1-.49*abs(x)/188));
   const a=x*.46+R(-67,68),w=R(1.6,9.4);
   g.beginPath();g.moveTo(x-w,240);g.quadraticCurveTo(x-w,228-h*.72,x+a,233-h);
   g.quadraticCurveTo(x+w,215-h*.72,x+w,242);
   g.fillStyle=pick(['#4b782e','#74a932','#378743','#a3bb39','#edde53','#7bb038']);g.fill();
   if(j%5===3){
    let t=x+a,y=233-h;
    line(t,y,t+13,y-43,'#d3d675',1.7);
    for(let j=0;j<8;j++)disk(g,t+j*1.68+R(-4,5),y-j*5.57,2.81,4.79,pick(['#ffea89','#dfb856','#f9ecad']),.31)
   }
  }
  g.restore();
  open(4);
  line(0,251,0,-146,'#594832',13);
  // Layered, uneven conifer clumps blend into deciduous woods as the ridge falls.
  const hues=['#134738','#195441','#1d5747','#246048','#39744d','#48854b','#72a252','#adb854'];
  let buds=[];
  for(let j=0;j<34;j++){
   let t=j*2.399,r=sqrt(rnd()),x=128*r*sin(t),y=-44+123*r*cos(t);
   if(abs(x)>74)y+=28;
   buds.push([x,y])
  }
  buds.sort((a,b)=>b[1]-a[1]);
  for(let [x,y] of buds){
   line(0,53,x,y,'#214432',5,x*.22);
   let r=R(42,75);disk(g,x,y,r*.86,r*.84,hues[1]);
   for(let i=0;i<92;i++){
    let a=i*2.399,d=sqrt(rnd())*r,X=x+sin(a)*d,Y=y+cos(a)*d,R1=R(5,19);
    const k=Math.floor(clamp(.39-(Y-y)/r*.31+R(-.21,.17)-y*.00046)*6.92);
    disk(g,X,Y,R1,R1*.77,hues[k]);
    for(let j=0;j<4;j++)disk(g,X+R(-12,12),Y+R(-10,8),R(2,7),R(3,9),hues[k+1],a)
   }
  }
  g.restore();
  open(5);
  for(let j=0;j<9;j++){
   const x=R(-130,130),dx=R(-144,144),y=R(-62,98);
   line(x*.45,242,x+dx,y,'#2c613c',3,dx*.18);
   for(let k=1;k<12;k++)for(let s of [-1,1]){
    let a=k/12,px=mix(x*.45,x+dx,a),py=mix(242,y,a);
    leaf(px,py,s*(1-.91*a)*69+dx*.111,R(-30,-15),9,leafPairs[floor(R(2,7))])
   }
  }
  g.restore();
  open(6);
  for(let i=0;i<27;i++){
   let x=R(-165,165),y=R(-118,132);
   line(x*.41,240,x,y,'#3f833b',4,x*.32);
   leaf(x,y,x*.14,.86*(y-128),R(6,16),leafPairs[floor(R(2,7))]);
   if(i%3!==0)continue;
   g.save();g.translate(x,y);
   for(let k=0;k<9;k++){g.rotate(.698);disk(g,0,13,6.64,13,'#fff9ea')}
   disk(g,0,0,7.3,7,'#e2a63d');g.restore()
  }
  g.restore();
  bloom(7,['#b43458','#d33458','#ea5076','#ff8296','#ffd9c8'],true);
  bloom(8,['#a39053','#c0ac6a','#ecc96d','#ffe0a9','#fffbd1'],true);
  randomSeed=preserve;
  const atlas=tex(g);atlas.anisotropy=2;
  return atlas
 }
 const herbs={p:[],u:[],c:[],i:[]};
 function card(i,x,y,z,w,h,yaw,lean=0,tilt=0,light=1){
  const {p,u,c,i:ind}=herbs,n=p.length/3;
  const a=cos(yaw)*w*.5,b=-sin(yaw)*w*.5,k=cos(lean)*h*.5,dx=sin(yaw)*h*.5*sin(lean),dz=cos(yaw)*h*.5*sin(lean);
  for(const [cx,cy] of [[-1,-1],[1,-1],[1,1],[-1,1]]){
   let uu=cx*cos(tilt)-cy*sin(tilt),vv=cy*cos(tilt)+cx*sin(tilt);
   p.push(x+a*uu+dx*vv,y+k*vv,z+b*uu+dz*vv);
   u.push((i%3+.5+cx*.485)/3,1-(floor(i/3)+.5-cy*.485)/3);
   const ll=(cy<0?.63:1.16)*light;c.push(ll,ll,ll)
  }
  ind.push(n,n+1,n+2,n,n+2,n+3)
 }
 function greenery(){
  if(!herbs.i.length)return;
  const m=new T.MeshLambertMaterial({map:botanical(),vertexColors:true,side:T.DoubleSide,alphaTest:.37});
  m.onBeforeCompile=sh=>{
   sh.vertexShader=sh.vertexShader.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\nobjectNormal=normalize(vec3(objectNormal.x*.22,.92,objectNormal.z*.22));');
   sh.fragmentShader=sh.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal*=faceDirection;')
  };
  m.userData.botanical=1;m.customProgramCacheKey=()=>'botanical';
  const mesh=meshFromBuffers(herbs.p,herbs.c,herbs.u,herbs.i,m,'Wildflower edges, rice, hedges and fir wood');mesh.castShadow=true
 }
 function hedge(x,y,z,r,count=7){
  for(let j=0;j<count;j++){
   let a=j*2.4,b=j%3?.55:.19;
   card(0,x+sin(a)*r*b,y+r*R(.27,.52),z+cos(a)*r*b,r*R(.92,1.69),r*R(.77,1.38),a,R(-.51,.68),R(-.51,.47),R(.78,1.19))
  }
 }
 function leaves(x,z,r,floral=false){
  let y=terrain(x,z)-.062;
  hedge(x,y,z,r,9);
  for(let i=0;i<7;i++){
   const a=i*2.4;
   card(i%3?5:3,x+r*.73*sin(a),y+r*.21,z+r*.73*cos(a),r*.73,r*.65,a,R(-.54,.28),R(-.22,.23))
  }
  if(floral)for(let i=0;i<8;i++){
   let a=i*2.4,f=R(.23,.75),px=x+r*f*sin(a),py=y+r*R(.67,1.15),pz=z+r*f*cos(a),c=pick([1,1,2]);
   let radius=R(.38,.63)*r;
   card(0,px,py-radius*.43,pz,radius*1.64,radius*1.31,a+.2);
   for(let k=0;k<3;k++)card(c,px,py,pz,radius,radius,a+k*1.15,k===1?-1.26:-.28,R(-.3,.3),R(.8,1.21))
  }
  shadow(x,z,1.04*r,.98*r,.69)
 }
 function wild(x,z,h){
  const y=terrain(x,z)-.012;
  for(let k=0;k<3;k++)card(k===2&&rnd()<.29?6:3,x,y+.38*h,z,h*1.37,h*1.08,2.08*k,R(-.17,.2),0,R(.8,1.07))
 }
 function farTree(x,z,h){
  const y=terrain(x,z);
  let offset=rnd()*PI;h*=.73;
  for(let i=0;i<3;i++)card(4,x,y+h*.411,z,h*R(1.,1.23),h*1.13,offset+PI*i/3,.031,.03,R(.68,1.09));
  shadow(x,z,h*.52,h*.51,.61);
  blot(x,z,.26*h,.28*h,h+y,0x437653)
 }

 // Mottled granite, wet paving and worn cedar share one noise atlas sampled in world space.
 function brushTexture(){
  const c=canvas(512),n=512,pix=c.createImageData(n,n);
  for(let j=0;j<n*n;j++){
   let i=4*j;
   pix.data[i]=255*rnd();pix.data[i+1]=255*rnd();pix.data[i+2]=255*rnd();pix.data[i+3]=255
  }
  c.putImageData(pix,0,0);
  const map=tex(c,true);map.wrapS=map.wrapT=T.RepeatWrapping;return map
 }
 const relief=brushTexture(),breeze={value:0};
 function varnish(){
  const materials=new Set();
  root.traverse(o=>{
   let m=o.material;
   if(!m||!m.isMeshLambertMaterial||materials.has(m)||m.userData.botanical||m.userData.washi||m.userData.keepCoat||m.alphaTest>0||m.transparent||o.name==='Rippling basin')return;
   materials.add(m);
   if(m.userData.windows||m.userData.foliage||m.userData.glow||m.userData.spray||!o.userData.live||!o.name)return;
   let floorCoat=o.name==='Hills and footpaths';
   const cacheKey=m.customProgramCacheKey(),prev=m.onBeforeCompile;
   m.customProgramCacheKey=()=>cacheKey+'-nature-'+(floorCoat?'road':'detail');
   m.onBeforeCompile=function(sh,renderer){
    prev.call(this,sh,renderer);
    sh.uniforms.brushAtlas={value:relief};sh.uniforms.gardenTime=breeze;
    sh.vertexShader='varying vec3 rainfall;\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nrainfall=(modelMatrix*vec4(transformed,1.)).xyz;');
    sh.fragmentShader='varying vec3 rainfall;uniform sampler2D brushAtlas;uniform float gardenTime;\n'+sh.fragmentShader.replace('#include <opaque_fragment>',`
      {
      vec3 nr=normalize(vec3(vec4(normal,0.)*viewMatrix));
      vec3 daylight=normalize(cameraPosition-rainfall);
      float angle=1.-max(.0,dot(nr,daylight));
      vec2 where=rainfall.xz+rainfall.y*vec2(.37,.83);
      vec3 fleck=texture2D(brushAtlas,where*.2331).rgb-.5;
      vec3 stain=texture2D(brushAtlas,where*.01241).rgb-.5;
      float viewDetail=1.-smoothstep(11.,46.,length(rainfall-cameraPosition));
      vec2 lookup=rainfall.xz+rainfall.y*vec2(.53,.86);
      lookup+=vec2(.057*sin(gardenTime+lookup.x),.033*cos(1.368*gardenTime+lookup.y));
      float l=texture2D(brushAtlas,lookup*.00689).r*.42+texture2D(brushAtlas,lookup*.031).b*.22+texture2D(brushAtlas,lookup*.00227).g*.36;
      float sat=smoothstep(.4,.64,l);
      float copper=smoothstep(.026,.183,diffuseColor.r-diffuseColor.b);
      float warm=pow(max(.0,nr.y),3.);
      float grain=texture2D(brushAtlas,vec2(where.x*.004,where.y*.28)).r;
      outgoingLight*=1.+(fleck.r*.153+fleck.b*.11+stain.g*.153+stain.r*.139+(grain-.5)*.117*copper)*viewDetail;
      outgoingLight+=max(.0,.12+fleck.g*.11-stain.b*.2)*mix(vec3(.068,.091,.12),vec3(.17,.138,.111),copper)*angle;
      float dust=smoothstep(.32,.5,fleck.b+.18*stain.b);
      outgoingLight+=dust*vec3(.061,.053,.042)*warm*viewDetail;
      outgoingLight*=.949-.154*(1.-sat)*viewDetail;
      float lightLevel=clamp(dot(outgoingLight,vec3(.88,1.32,.71)),.09,1.);
      outgoingLight+=diffuseColor.rgb*(.31*sat+.64*pow(sat,4.))*warm*viewDetail*lightLevel*vec3(1.,.886,.628);
      ${floorCoat?`
      float grassiness=smoothstep(.015,.113,diffuseColor.g-diffuseColor.r);
      float wet=texture2D(brushAtlas,where*.00326).b*.69+.31*stain.b;
      float pool=smoothstep(.541,.65,wet)*viewDetail*(1.-grassiness)*smoothstep(.39,.84,angle);
      outgoingLight=mix(outgoingLight,vec3(.307,.529,.687)*(.81+.19*sat)*(.33+.67*lightLevel),pool*.54);
      outgoingLight*=.94+grassiness*.12;
      outgoingLight+=grassiness*stain.b*vec3(.057,.08,.031);
      `:`
      float polished=smoothstep(.161,.55,copper)*smoothstep(.234,.479,grain)*angle;
      outgoingLight+=vec3(.114,.079,.061)*polished*viewDetail;
      `}
      }
      #include <opaque_fragment>
    `)
   };
   m.userData.keepCoat=1;m.userData.maps=(m.userData.maps||[]).concat(relief);m.needsUpdate=true
  });
 }
 function engravings(){
  let n=0;
  
  for(let i=0;i<1650;i++){
   const x=lake?R(-2.63,2.63):R(6.37,9.64),z=lake?R(32,83):R(4,44);
   let y=ground(x,z);
   if(lake&&z>34&&z<73.6) y=stairs(34+(.5+floor((z-34)/.33))*.33)-.017;
   if(!lake&&z>33.03&&abs(x-8)<.77)y+=.043;
   if(n>=330||abs(x-(lake?0:8))<1.03&&i%6!==0)continue;
   const r=R(.013,.049),h=y+.018;let a=R(0,TAU);
   face(pick([0xcb992f,0xf2b447,0xfde1d0,0xf7d4de,0x895220,0x9c5b2c]),[x-r*cos(a),h,z-r*sin(a)],[x-r*.44*sin(a),h+.004,z+r*.44*cos(a)],[x+r*cos(a),h,z+r*sin(a)],[x+r*.44*sin(a),h+.003,z-r*.44*cos(a)]);
   n++
  }
  for(let i=0;i<15500;i++){
   let x=R(-110,110),z=R(-106,112);
   if(i<3000){x=R(-50,50);z=R(-41,47)}if(i<2200){x=R(-2.14,2.12)+(lake?0:8);z=lake?R(29,92):R(33,58)}
   disk(lawn,x,z,R(.03,.24),R(.016,.103),pick(['#39281e5a','#7a923759','#faf0c05f','#fff5cf4f','#1e49354e']),R(0,PI))
  }
 }
 function detailPlanting(){
  if(lake){
   market();
   // Conifer ridges layered around the lake, with a denser fringe of shoreline thickets.
   for(let i=0;i<980;i++){
    let a=rnd()*TAU,r=R(1.13,1.69),x=sin(a)*80*r,z=cos(a)*55*r-50;
    if(xy(x,z)>132||z>3||bay(x,z)<3)continue;
    farTree(x,z,R(5.38,12.83))
   }
   for(let i=0;i<96;i++){
    let side=i%2?1:-1,x=R(3.67,8.69)*side,z=R(34.2,76.1);
    let y=terrain(x,z);hedge(x,y,z,R(.71,1.92));wild(x,y>3?z+.17:z,.604)
   }
   for(let j=0;j<99;j++){
    let x=R(-83,83),z=R(4,6.46);
    if(abs(x)<4)continue;
    if(terrain(x,z)>W+.06)hedge(x,terrain(x,z),z,R(.42,1.02),6)
   }
   for(let side of [-1,1]){
    for(let j=0;j<7;j++){
     let x=side*R(4.18,8.41),z=R(73,83);
     leaves(x,z,R(.49,1.23),j%2===0)
    }
    for(let j=0;j<47;j++){
     let x=side*R(11,20),z=R(79,102);
     hedge(x,terrain(x,z),z,R(1,2.62),6)
    }
    for(let j=0;j<11;j++)plant(side*(11.6+R(.4,8)),78+j*2.66,R(8,17),'pine');
    for(let j=0;j<7;j++)plant(side*(.92+2.67*j),102.17+R(-1.5,3.91),R(8,19),'green')
   }
  }else{
   // Understory follows the shore beyond the lanterns, down to the island's edge.
   for(let j=0;j<370;j++){
    let a=TAU*j/370,r=2;
    for(let g=2;g<68;g+=.53)if(ponds(g*sin(a),g*cos(a))<.15)r=g;
    r+=R(.346,3.55);let x=r*sin(a),z=r*cos(a);
    if(abs(x-8)<2.82)continue;
    let y=terrain(x,z);hedge(x,y,z,R(.42,1.56),6);
    if(j%2===0)wild(x-.39,z+.21,R(.46,.91))
   }
   for(let j=0;j<58;j++){
    let a=R(0,TAU),x=8+sin(a)*R(7.57,10.276),z=cos(a)*R(6.26,9.56)-3.21;
    if(abs(x-8)<2.01)continue;
    if(j%2===0)rocky(x,z,R(.42,1.26));
    hedge(x,terrain(x,z),z,R(.574,1.65));
   }
   for(let j=0;j<146;j++){
    let side=j%2?-1:1,z=R(32.76,58),x=8+side*R(2.74,7.92);
    hedge(x,terrain(x,z),z,R(.54,1.43),6);
    wild(x,z,.68);if(j%5===2)for(let a=0;a<3;a++)card(a===1?5:6,x-1.151*side,terrain(x-1.151*side,z)+.21,z,.958,.627,j*.07+a*1.17,.176);
    x=8+side*R(1.14,2.59);wild(x,z,R(.17,.37))
   }
   for(let i=0;i<122;i++){
    let x=-41+R(-11,11),z=-41.3+R(-12,11);
    if(abs(x+41)<5.99&&abs(z+41.3)<3.41)continue;
    hedge(x,terrain(x,z),z,R(.46,1.289));
    if(i%6===0)leaves(x,z,.56,true)
   }
   for(let k=-5;k<=5;k++){
    for(let v=0;v<3;v++){let x=8+R(-4,4)+k*6.64,z=R(-41,-37);if(abs(x-8)>2.34)plant(x,z,R(8,17),pick(['green','green','pine','green','willow']))}
   }
   for(let i=0;i<87;i++){
    let x=R(62,99),z=R(-87,-56);
    if(abs(x-81)<2.32||abs(z+72)<7.8)continue;
    hedge(x,terrain(x,z),z,.844)
   }
   for(let i=0;i<44;i++){
    let x=R(2.66,13.7),z=R(-22,24);
    if(abs(x-8)>2.81&&ponds(x,z)<-1.51)lily(x,z,R(.118,.357),i%5===1)
   }
  }
 }

 function path(points,w=2.7,shade='#b9a788',closed=false){
  strip(points,w+.36,'#533e2e5a',closed);
  strip(points,w+.15,'#d3c4a4',closed);
  strip(points,w,shade,closed)
 }
 function footprint(x,z,w,d,h,color=0x736a67){
  shadow(x+1.5,z+1,w*.91,d*.95,.6);
  lawn.fillStyle='#a29885';lawn.fillRect(x-w*.54,z-d*.55,w*1.08,d*1.1);
  blot(x,z,.59*w,.58*d,h,color)
 }
 function townHouse(x,z,w,d,f,turn,style){
  const y=terrain(x,z);
  const front=abs(cos(turn))>.707;
  footprint(x,z,front?w:d,front?d:w,f*3+y);
  house(x,y-.043,z,w,d,f,turn,style)
 }
 function signpost(x,z,words,turn=0){
  const y=terrain(x,z);
  box(x,y+.857,z,.42,1.79,.156,darkWood,turn);
  box(x,y+1.754,z,.608,.159,.302,tile,turn);
  if(kit.sign)kit.sign(x+.081*sin(turn),y+.985,z+.081*cos(turn),words,.357,1.32,'#5b4334','#ffecc5',turn,true)
 }
 function lily(x,z,r,bloom){
  let last;
  const c=pick([0x658e57,0x548744,0x96bd5f,0x78ab4b]),y=W+.024+R(0,.018),b=R(-PI,PI);
  for(let i=0;i<=11;i++){
   const a=i*TAU/12+b,p=[x+r*sin(a),y+.009*sin(a*3),z+r*cos(a)];
   if(i)face(c,[x,y,z],last,p,null,1+.12*cos(a*2));last=p
  }
  if(bloom)for(let i=0;i<10;i++){
   let a=i*2.4,u=.24*r*sin(a),v=.24*r*cos(a);
   face(i%2?0xffcfdd:0xff9dbe,[x,y,z],[x+.55*u+.4*v,y+r*.17,z+.55*v-.4*u],[x+u,y+r*R(.28,.49),z+v],[x+.55*u-.4*v,y+.21*r,z+.55*v+.4*u])
  }
 }
 function garden(){
  // Distinct ring walks connect the pond, lawn, formal allée, greenhouse and hill grove.
  let ring=[];
  for(let i=0;i<132;i++){
   let a=i*TAU/132,b=2;
   for(let j=3;j<78;j++)if(ponds(j*sin(a),j*cos(a))<1.9)b=j;
   ring.push([(b+4)*sin(a),(b+4)*cos(a)])
  }
  path(ring,3.1,'#afa88d',true);
  path([[8,33],[8,58],[18,73],[42,86],[80,86],[111,66],[120,4],[113,-66],[90,-89],[64,-92],[4,-114],[-58,-110],[-96,-72],[-119,-18],[-125,39],[-104,85],[-69,104],[-27,86],[8,58]],3.78,'#b0a789');
  path([[-103,86],[-84,63],[-86,47],[-76,29],[-64,9],[-62,-16],[-97,-77]]);
  path([[-58,-110],[-50,-70],[-41,-33]],3.25);
  path([[7,7],[8,-17],[8,-59],[4,-114]],1.96);
  path([[53,4],[65,-6],[81,-6],[120,4]]);
  path([[52,22],[81,21],[120,8]]);
  path([[81,86],[81,-63]],5.8,'#b99f79');
  path([[8,33],[8,6],[8,0]],2.78,'#aba082');
  // Dark braided coping and wet stepping stones in the shrine approach.
  for(let i=0;i<26;i++){
   let x=8+.19*sin(i*1.63),z=33+i*.95,top=terrain(x,z);
   stone(x,top-.052,z,R(.64,.88),.096,.483,pick([0x91908b,0x7d817e,0x8c918b,0x697670]),15,.91)
  }
  // Raked island, veranda and one rolling arch.
  arch(8,5.3,33.1,1.46,3.05,F+.043,true);
  pavilion(8,-1,1.012,9.43,6.53,true);
  signpost(5.37,4.47,'雨音茶寮');
  for(const side of [-1,1]){
   for(const z of [4.7,34.2,43.7]){
    const x=8+side*2.36;lantern(x,terrain(x,z),z,1.82)
   }
   for(let i=0;i<13;i++){
    let x=8+side*R(2.34,3.55),z=34.4+i*.79;
    leaves(x,z,R(.43,.85),i%2===0)
   }
  }
  plant(-.13,-2,9,'pine',1.22);plant(16.17,-1.3,7.5,'willow');
  plant(14.83,-8.36,8.8,'maple');
  plant(5.83,-11.05,8.64,'pink');
  for(let i=0;i<28;i++){
   let z=-4.66-i*1.035,x=8+sin(i*.53)*.79;
   let y=max(W+.147,terrain(x,z)+.021);
   stone(x,W-.128,z,R(.594,.832),y-W+.128,.564,pick([0x858982,0x777d77,0xa09d88]),13,.91);
   deckBox(x,z,1.34,1.041,y)
  }
  // Second, sheltered path beneath the boughs.
  pavilion(-41,-41.3,terrain(-41,-41.3)+.44,11.84,6.42,false);
  for(let x of [-1,1])plant(-41+8.13*x,-40,11.3,'green');
  for(let i=0;i<28;i++){
   const x=-56.1+R(-.45,.31),z=-13.9-i*.785;
   const y=terrain(x,z),h=R(5.8,9.65),tilt=R(-.5,.5);
   tube([x,y,z],[x+tilt,y+h,z+.15],.079,0x7c9642,5,.047);
   for(let k=1;k<10;k++){
    let xx=x+k*.1*tilt,yy=y+h*k*.1,zz=z+k*.015;
    if(k%2===0)tube([xx,yy,zz],[xx,yy+.039,zz],.084,0x445932,5);
    if(k>5)for(let m=0;m<5;m++){
      let a=m*2.4,L=R(1.3,2.22);
      card(5,xx+L*.34*sin(a),yy+L*.24,zz+L*.34*cos(a),L*1.06,L,a,.79,.41)
    }
   }
  }
  // Koi-like glints under drifting rosettes, and carefully planted margins.
  for(let k=0;k<18;k++){
   let x=R(-28,32),z=R(-24,23);
   for(let i=0;i<14;i++){
    let a=x+R(-2.4,2.4),b=z+R(-1.8,1.8);
    if(ponds(a,b)<-1.32&&abs(a-8)>2.13)lily(a,b,R(.134,.425),i%4===1)
   }
  }
  for(let i=0;i<130;i++){
   const a=i*TAU/130;let r=2.5;
   for(let j=2;j<76;j+=.44)if(ponds(j*sin(a),j*cos(a))<.11)r=j;
   const x=(r+.24)*sin(a),z=(r+.24)*cos(a);
   if(abs(x-8)<2.2)continue;
   rocky(x,z,R(.43,1.61));
   wild(x+.39,z+.67,R(.32,.814));
   if(i%3===1)leaves(x+.76*sin(a),z+.76*cos(a),R(.48,1.41),i%9===1);
   if(i%10===2)plant(x+2.6*sin(a),z+2.6*cos(a),R(6.35,9.24),pick(['green','willow','pine','pink']))
  }
  // Conservation greenhouse with light glass bands and a raised lantern roof.
  const iron=0x426663;
  const glass=new T.MeshLambertMaterial({color:0x84c9c6,side:T.DoubleSide,opacity:.46,transparent:true,depthWrite:false});
  const glazing={p:[],i:[]};
  function glassPlate(x,y,z,w,d,tilt=0,wall=false){
   let start=glazing.p.length/3;
   for(let [i,j] of [[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]]){
    glazing.p.push(x+i*w*cos(tilt),y+i*w*sin(tilt)+(wall?j*d:0),z+(wall?0:j*d))
   }
   glazing.i.push(start,start+1,start+2,start,start+2,start+3)
  }
  footprint(81,-72,37,18,12);
  for(let end of [-1,1]){
   const z=-72+8*end;
   for(let j=-9;j<=9;j++){
    let u=81+1.89*j,h=4.86+3.39*Math.cos(j*1.57/9);
    if(j)box(u,F+h*.5,z,.113,h,.164,iron);
    if(j<9&&abs(j+.5)>1){
     let h2=4.86+3.39*Math.cos((j+.5)*1.57/9);
     glassPlate(u+.945,F+h2*.5,z,1.872,h2,0,true);block(u+.945,z,1.872,.043,F,F+h2)
    }
   }
   box(81,F+4.8,z,34,.185,.25,iron);
   box(81,F+3.1,z,34,.095,.18,iron)
  }
  for(let k=0;k<7;k++){
   const z=-80.1+2.7*k;
   for(let j=-9;j<9;j++){
    let x=81+1.89*j,h=4.86+3.39*Math.cos(j*1.57/9),h2=4.86+3.39*Math.cos((j+1)*1.57/9);
    tube([x,F+h,z],[x+1.89,F+h2,z],.069,iron,5);
    if(k===0){
     glassPlate(x+.945,F+(h+h2)*.5,-72,hypot(1.89,h2-h),16.41,atan2(h2-h,1.89));
     box(x,F+h,-72,.097,.084,16.51,iron)
    }
   }
   for(let x of [64,98])box(x,3.04,z,.16,4.86,.162,iron)
  }
  meshFromBuffers(glazing.p,null,null,glazing.i,glass,'Winter garden glazing');
  for(let x of [64,98]){box(x,3.04,-72,.026,4.89,16,glass);block(x,-72,.038,16,F,F+4.87)}
  for(let side of [-1,1])for(let i=0;i<4;i++){
   const x=81+side*(3+i*3.82);
   box(x,F+.215,-72,2.74,.452,11,0x895841);
   plant(x,-72,5-i*.34,'green');
   plant(x,-68,R(2,3),'willow');
   for(let k=0;k<14;k++){
    let v=-77+k*.77,s=R(.65,1.11),u=x+.72*sin(k*1.61);
    for(let i=0;i<3;i++)card(i?5:0,u,F+.393+s*.34,v,1.66*s,s*1.28,i*1.29,-.71+i*.29,.17);
    if(k%2===1)card(6,u,F+.42+s*.44,v,s,s*1.18,k*.69,.33)
   }
  }
  // Colour beds and double rows of trees.
  for(let side of [-1,1])for(let j=0;j<14;j++){
   let x=81+side*5.78,z=55-8.29*j;
   plant(x,z,11.634+R(-.66,.66),j%5?'green':'gold',.97);
   if(j%3===1)lantern(x-side*1.614,F,z+4,1.417);
   if(j===4||j===7)continue;
   let u=x+side*8.41;
   box(u,F+.18,z,8.32,.376,6.65,0x436d3b);
   for(let m=0;m<5;m++){
    const v=z+(m-2)*1.073;
    for(let n=-5;n<=5;n++){
     const xx=u+n*.711+R(-.113,.113),zz=v+R(-.19,.19),r=R(.61,.84);
     card(0,xx,F+.491,zz,1.21,.754,0,-.22,.16);
     for(let i=0;i<2;i++)card([7,2,8,8,1][(m+j)%5],xx,F+.648,zz,r*1.29,r,i*1.61,-.497-j*.029,R(-.2,.2))
    }
   }
  }
  for(let [x,z,h,k] of [[2,36,10,'pink'],[14.3,38,11,'green'],[1.1,34,9,'willow'],[22,36,8,'maple'],[-5,36,8,'green'],[47,-10,14,'willow'],[53,-16,12,'pink']])plant(x,z,h,k);
  for(let i=0;i<449;i++){
   let x=R(-126,123),z=R(-122,126);
   if(volume(x,z)<10 || (x>56&&x<103&&z<63&&z> -89) || (abs(x-8)<5&&z<67&&z> -102) || (z< -30&&z> -50&&abs(x+41)<11))continue;
   if(x< -75&&z>71)continue;
   if(xy(x,z)<68||i%3===0)plant(x,z,R(5.1,14),pick(['green','pine','pink','green','willow','green','green']));
   else farTree(x,z,R(6,13))
  }
  // Slender glass towers behind the gardens, always reachable on foot.
  for(let i=0;i<20;i++){
   let x=-125+i*13.43,z=-130+R(-1.3,1.32);
   townHouse(x,z,11.8,10.63,2+floor(R(3,12)),0,6+i%2)
  }
  for(let x of [28,40]){
   townHouse(x,-111,11.31,15.93,18,0,7);
   for(let j=-2;j<=2;j++)box(x+2.39*j,28,-102.94,.401,54.24,.202,0x8797a2);
   box(x,55.93,-111,11.4,3,15.61,0x7a8e9b);
   tube([x,56,-111],[x,65,-111],.141,trim,6,.063)
  }
  return [['朱桥听雨',7.72,36.86,1,-5],['池心茶寮',8,5.57,0,-2],['莲池飞石',8.77,-20.185,-178,-5],['林间竹径',-49.5,-32.7,42,-4],['花径温室',81,-44.3,0,-4],['林荫长廊',81,58,0,-5]]
 }
 function cedar(tone){
  const g=canvas(512),n=512,base=g.createLinearGradient(0,0,0,n),save=randomSeed;
  base.addColorStop(0,'#562227');base.addColorStop(.013,'#f9ce89');base.addColorStop(.083,tone);
  base.addColorStop(.72,tone);base.addColorStop(.97,'#9f683e');base.addColorStop(.99,'#5b362d');
  g.fillStyle=base;g.fillRect(0,0,n,n);
  for(let i=0;i<300;i++){
   const x=R(-55,318),y=R(0,n);
   g.strokeStyle=pick(['#ffdc993a','#c173372d','#84433533','#452d2335','#ffc47e40']);
   g.lineWidth=R(1.21,5.16);
   g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+85,y+R(-16,16),x+157,y+R(-14,14),x+R(122,395),y+R(-12,12));g.stroke()
  }
  for(let j=0;j<2;j++){
   let x=R(76,436),y=R(66,411);
   disk(g,x,y,5,16,'#663c287e');
   for(let i=1;i<=6;i++){g.beginPath();g.ellipse(x,y,7+i*4.8,14+i*3.85,0,0,TAU);g.lineWidth=2;g.strokeStyle='#72362d43';g.stroke()}
  }
  for(let x of [37,475])for(let y of [103,392]){
   disk(g,x,y,3.8,21,'#512e229c');disk(g,x,y,2.7,14,'#333e45');disk(g,x-.4,y-4,1.78,6.2,'#f6c374')
  }
  randomSeed=save;
  return new T.MeshLambertMaterial({map:tex(g)})
 }
 function lanternLight(c,folded=false){
  const g=canvas(256);
  let glow=g.createRadialGradient(123,121,16,126,129,155);
  glow.addColorStop(0,'#fffbde');glow.addColorStop(.53,'#ffd993');glow.addColorStop(1,'#ed8050');
  g.fillStyle=glow;g.fillRect(0,0,256,256);
  if(folded){
   for(let j=0;j<27;j++){
    g.fillStyle='#ffdba496';g.fillRect(0,j*9.4,256,2.2);
    g.fillStyle='#6830217f';g.fillRect(0,j*9.4+2.2,256,1.85)
   }
  }else{
   g.strokeStyle='#43372d';g.lineWidth=11;
   g.strokeRect(16,14,224,228);
   for(let x of [76,179])g.strokeRect(x,7,1,244);
   for(let y of [70,178])g.strokeRect(7,y,244,1);
   g.beginPath();g.arc(127,128,48,0,TAU);g.lineWidth=6;g.stroke()
  }
  const m=new T.MeshLambertMaterial({color:c,map:tex(g),emissive:0x151211});
  m.userData.washi=true;m.emissiveMap=m.map;return m
 }
 const amber=lanternLight(0xfff5cd),ivory=lanternLight(0xffebde,true),vermilion=lanternLight(0xe44932,true);
 const planks=['#a2724c','#b78153','#9b7253'].map(cedar);
 // Hand-dyed shop curtains and potted plants along the old waterside market.
 function market(){
  const indigo=0x164465;
  const banners=[['茶処',indigo,'#224359'],['米菓',0xac4130,'#a6352b'],['手芸',0x216454,'#1d5b47'],['甘味',0x984161,'#802e4b'],['陶房',0xa44432,'#9d372c']];
  function noren(x,z,i,side){
   const [brand,tint,ink]=banners[i%banners.length];
   const balcony=z+.35*side;
   box(x,F+2.435,balcony,5.216,.08,.12,wood);
   box(x,F+2.57,balcony,5.343,.145,.946,0x354854,0,side*.138);
   box(x,F+2.503,balcony+side*.439,5.422,.075,.14,trim);
   for(let k=-2;k<=2;k++){
    let xx=x+.736*k,zz=balcony+.138*side,y=F+2.052;
    const motif=k===0?.125:.076;
    for(let m=0;m<5;m++){
     let q=(u,v)=>[xx+.713*(u/5-.5),y+(v-.5)*.731+.046*sin(k+.67)*v,zz+side*(.069*cos(u*1.33+.227*k)+.036*(1-v))];
     face(tint,q(m,0),q(m+1,0),q(m+1,1),q(m,1),1.02+.248*sin(m*1.33+.227*k))
    }
    box(xx,y-.282,zz+side*.111,.689,.024,.019,0xffefd1);
    if(abs(k)!==1){
     const x1=[xx,y+.162,zz+side*.119],x2=[xx+motif,y,zz+side*.119],x3=[xx,y-.162,zz+side*.119],x4=[xx-motif,y,zz+side*.119];
     face(0xf9e3b3,x1,x2,x3,x4)
    }
   }
   const sx=x+2.337;
   box(sx,F+1.812,z+.731*side,.096,1.363,.53,0x5a3020);
   if(kit.sign)kit.sign(sx+.057,F+1.819,z+.734*side,brand,.465,1.295,ink,'#f5deb3',PI*.5,true);
   paperLamp(x-2.191,F+1.984,z+.641*side,.219,i%2?0xff6342:0xffd39d)
  }
  for(let j=0;j<10;j++){
   const x=9.4+7.996*j;
   if(j===5)continue;
   noren(x,27.54,j,1);
   for(let s of [-1,1]){
    let u=x+2.613*s,v=27.983;
    tube([u,F,v],[u,F+.292,v],.139,0x984d32,7,.21);
    tube([u,F+.283,v],[u,F+.343,v],.227,0xb75b41,7);
    for(let k=0;k<4;k++)card(k===1?6:0,u,F+.553,v,.791,.671,k*1.31,-.47,k*.084)
   }
  }
  for(let j=0;j<8;j++){
   let x=-11.086-8.8*j;
   if(j%2===1)noren(x,21.664,j,1);
   for(let i=0;i<2;i++){
    let xx=x+2.6*(i?-1:1),z=22.396;
    box(xx,F+.115,z,1.479,.26,.496,wood);
    for(let k=-2;k<=2;k++){
     let u=xx+.241*k;
     card(0,u,F+.423,z,.67,.65,k*.73,-.174);
     card(j%3===2?6:j%3===1?1:7,u,F+.549,z+.126,.303,.295,k*.44,-.831)
    }
   }
  }
  for(let j=-7;j<8;j++){
   if(!j)continue;
   const x=Math.sign(j)*(12+(abs(j)-1)*9.28);
   const z=32.661;
   if(j%3===1)noren(x,33.431,j+5,-1);
   for(let sign of [-1,1]){
    let xx=x+2.446*sign,h=terrain(xx,z);
    hedge(xx,h,z,.56,4);wild(xx+.276,z-.51,.38)
   }
   if(j%2===0){
    box(x,F+.437,z,1.843,.116,.447,planks[1]);
    box(x,F+.669,z+.206,1.853,.231,.053,wood);
    for(let sign of [-1,1])box(x+sign*.711,F+.217,z,.103,.435,.353,darkWood)
   }
  }
  for(let j=-2;j<=2;j++){
   let x=25+j*9.37;
   const y=terrain(x,30.7);
   for(let sign of [-1,1]){
    let u=x+sign*3.938;
    tube([u,y,32.07],[u,y+3.57,32.07],.047,darkWood,6);
    tube([u,y+3.44,32.07],[u,y+3.56,32.07],.063,brass,6)
   }
   let at=t=>[x+7.876*(t-.5),y+3.51-1.29*t*(1-t),32.07];
   for(let i=0;i<9;i++){
    tube(at(i/9),at((i+1)/9),.014,darkWood,4);
    if(i%2===0){
     let [xx,yy,zz]=at((i+.5)/9);
     paperLamp(xx,yy-.338,zz,.126,i%4?0xffd39d:0xff6342)
    }
   }
  }
  const paver=(x,z)=>disk(lawn,x,z,R(.043,.174),R(.044,.117),pick(['#40362639','#6f5c4533','#fff7e855','#b94f202e']),R(0,PI));
  for(let j=0;j<3700;j++)paver(R(-74,76),R(26.93,32.47));
  for(let j=0;j<45;j++){
   const x=R(45.14,49.07),z=R(44.5,100);
   wild(x,z,R(.36,.77));
   if(j%3===0)hedge(x-1.297,terrain(x-1.297,z),z,R(.57,1.227),5)
  }
 }


 // One tiny dynamic mesh drives all the koi. Spines flex through the turn as tails trail behind.
 function carp(){
  const pts=[],faces=[],colors=[],seek=[],color=new T.Color(),body=[.012,.057,.072,.062,.042,.022,.011,.049];
  for(let k=0;k<11;k++){
   const x=k<4?4.05:k<8?12.57:10.84,z=k<4?16.53:k<8?22.74:-20.63;
   seek.push([x,z,k*2.42,R(.61,.97),R(.954,1.72),R(.1,.194),R(2.31,3.94)]);
   let base=pts.length/3;
   for(let j=0;j<8;j++){
    for(let i=0;i<3;i++){
     const c=j>5||i===0&&j===3?0xd7834b:k%4===0?0xf2dd91:
      k%3===0&&i===2&&j<4?0x323a36:(k+i*j)%3===1&&j<5?0xffeee3:0xf45925;
     color.set(c).lerp(new T.Color(0x22908f),.143);
     colors.push(color.r,color.g,color.b);
     pts.push(0,0,0);
     if(i>0&&j>0){
      const v=base+j*3+i;
      faces.push(v-4,v-1,v,v-4,v,v-3)
     }
    }
   }
  }
  const mat=new T.MeshBasicMaterial({vertexColors:true,transparent:true,opacity:.73,side:T.DoubleSide,depthWrite:false});
  mat.forceSinglePass=true;
  const shoal=meshFromBuffers(pts,colors,null,faces,mat,'Koi');
  const p=shoal.geometry.attributes.position;
  p.setUsage(T.DynamicDrawUsage);
  shoal.geometry.boundingSphere=new T.Sphere(new T.Vector3(8,0,1),29);
  anim.push((dt,t)=>{
   let n=0;
   for(const [x,z,phase,size,rx,rate,rz] of seek){
    let a=t*rate+phase,cx=x+rx*sin(a),cz=z+rz*cos(a);
    let ux=rx*cos(a),uz=-rz*sin(a),d=hypot(ux,uz);
    ux/=d;uz/=d;
    for(let j=0;j<8;j++){
     let glide=(3-j)*.084*size,bend=sin(t*5.33+phase-j*.69)*.111*size*(j/7)**2;
     for(let k=-1;k<=1;k++){
      let sway=body[j]*size*k+bend;
      p.setXYZ(n++,cx+glide*ux+sway*uz,W+.0121,cz+glide*uz-sway*ux)
     }
    }
   }
   p.needsUpdate=true
  })
 }


 let spots=lake?lakeside():garden();
 detailPlanting();engravings();greenery();finishLand();if(!lake)carp();varnish();
 let elapsed=0;
 return {ground,spawn:spots[0].slice(1),spots,update(dt,t){elapsed+=dt;breeze.value=elapsed;for(const run of anim)run(dt,Number.isFinite(t)?t:elapsed)}};
  function torii(x,z,y,k=1){
  const red=0xd84928,orange=0xf35a29,ink=0x242330;
  function beam(u,v,w,a,b,d,color,rot=0){box(x+k*u,y+k*v,z+k*w,a*k,b*k,d*k,color,0,0,rot)}
  for(let side of [-1,1]){
   const u=2.26*side;
   tube([x+u*k,y-.24*k,z],[x+(u-.134*side)*k,y+4.92*k,z],.237*k,red,12,.184*k);
   block(x+k*u,z,.395*k,.394*k,y-.24*k,y+4.77*k);
   tube([x+u*k,y-.27*k,z],[x+u*k,y+.58*k,z],.269*k,ink,14,.258*k);
   for(let [h,r,m] of [[.13,.317,0x688477],[.546,.279,ink],[.613,.271,brass],[.649,.267,ink],[4.524,.254,brass],[4.617,.299,ink],[4.74,.281,orange]])tube([x+(u-.025*side*h)*k,y+h*k,z],[x+(u-.025*side*h)*k,y+(h+.067)*k,z],r*k,m,10);
   beam(side*2.44,4.03,0,.109,.524,.174,orange);
   for(let [lift,c,d] of [[4.942,red,.25],[5.09,ink,.15]]){
    beam(side*3.064,lift+.078,0,1.27,d,.577,c,.132*side);
    beam(side*3.922,lift+.236,0,.512,d,.593,c,.31*side)
   }
  }
  beam(0,3.99,0,6.51,.301,.249,red);
  beam(0,4.385,0,.296,.88,.184,orange);
  beam(0,4.835,0,7.22,.178,.286,red);
  beam(0,4.94,0,4.92,.246,.57,red);
  beam(0,5.096,0,4.952,.15,.6,ink);
  for(let d of [-1,1]){
   beam(0,4.316,d*.176,.635,1.125,.125,brass);
   beam(0,4.316,d*.235,.583,1.075,.058,ink);
   if(kit.sign)kit.sign(x,y+4.301*k,z+d*.273*k,'水守宮',.485*k,.912*k,'#263638','#f5d98b',d<0?PI:0,true)
  }
  const rope=u=>[x+k*2.21*u,y+k*(3.304+.434*u*u),z+.179*k];
  for(let j=0;j<21;j++){
   let u=j/10.5-1;
   tube(rope(u),rope(u+.098),.036*k,0xd2a861,6);
   if(j%3===2){
    let [xx,yy,zz]=rope(u);
    tube([xx,yy,zz],[xx,yy-.237*k,zz],.034*k,0xb99655,5,.068*k)
   }
   if(j%3===0&&j>0){
    let [xx,yy,zz]=rope(u);
    for(let a=0;a<3;a++)box(xx+(.079*(a%2)-.04)*k,yy-(a*.125+.063)*k,zz+k*a*.017,.103*k,.203*k,.013*k,0xfff8db,0,0,(-1)**a*.59)
   }
  }
  shadow(x,z,3.97*k,1.48*k)
 }
 function shrine(){
  // 120 continuous stone treads, a ritual rope and twin rows of votive lamps.
  path([[0,4],[0,35],[0,89]],5.4,'#b6ad9a');
  path([[-14,77],[-14,97],[14,97],[14,77]],3.42,'#cfbd98',true);
  for(let i=0;i<120;i++){
   let z=34+(i+.5)*.33,y=stairs(z);
   box(0,y-.263,z,5.23,.49,.331,pick([0x808988,0x929894,0x8d8682]));
   box(0,y-.027,z-.147,5.18,.042,.048,0xcac6af);
   if(i%4===0)for(let d of [-1,1]){
    box(d*2.79,y-.135,z+.427,.368,.537,1.475,0x687573,0,-.423);
    box(d*2.79,y+.139,z+.427,.396,.104,1.491,0x9c9a8f,0,-.423)
   }
  }
  deckBox(0,53.8,5.51,39.6,(x,z)=>stairs(z));
  for(let [z,k] of [[32.8,1],[53.4,.985],[67.81,1.35]])torii(0,z,stairs(z),k);
  for(let i=0;i<8;i++){
   const z=35.67+i*5.08;
   for(let sign of [-1,1]){
    const x=3.57*sign;
    lantern(x,ground(x,z)-.04,z,1.84,true);
    if(i%2===0)plant((6+R(0,1.25))*sign,z-1,R(11.43,17.82),'pine',1.12)
   }
  }
  for(let i=0;i<16;i++)for(let sign of [-1,1]){
   const x=sign*(3.56+rnd()*1.16),z=37.27+i*2.348;
   rocky(x,z,R(.51,1.194));leaves(x-.42*sign,z-.675,.913,i%5===2)
  }
  const h=F+17.82;
  platform(0,h+.81,91.62,15.43,10.46,darkWood);
  for(let i=0;i<5;i++){
   let y=h+.131+i*.145,z=84.94+i*.328;
   box(0,y-.104,z,5.85,.21,.352,0xb0a894);
   deckBox(0,z,5.8,.347,y)
  }
  const red=0xb93320,accent=0xf3e6cd;
  box(0,h+2.862,92.568,12.136,4.12,6.39,accent);
  block(0,92.568,12.136,6.39,h,h+8);
  for(let i=-3;i<=3;i++){
   const x=i*2.026;
   if(i<3)screen(x+1.018,h+1.051,89.292,2.031,2.893,0,i===-1||i===0?0x63342a:0xf4d5a8);
   for(let z of [89.191,95.837]){
    box(x,h+2.79,z,.22,3.99,.24,red);box(x,h+1.136,z,.263,.59,.263,darkWood)
   }
  }
  for(let i of [-1,1])for(let z of [89,91,93,95])box(i*6.095,h+2.76,z,.207,3.9,.23,red);
  box(0,h+4.093,92.14,13.54,.39,7.412,red);
  box(0,h+4.369,92.14,14.23,.114,7.717,accent);
  box(0,h+4.652,92.14,14.53,.283,8.16,red);
  tileRoof(0,h+4.88,92.063,17.74,12.74,3.07,0x2b4b52);
  for(let i of [-1,1]){
   let x=2.376*i;
   tube([x,h+.79,87.136],[x,h+4.373,87.136],.158,red,10);
   block(x,87.136,.289,.289,h+.73,h+4.277);
   for(let j=0;j<4;j++) box(x,h+3.82+j*.14,87.136,.384+j*.25,.153,.535+.123*j,j%2?red:accent);
   for(let j=0;j<3;j++)paperLamp(x+.85*i+j*1.461*i,h+3.557,87.97,.326);
   for(let j=0;j<2;j++)lantern(i*(4.316+j*1.88),h,84.93-j*3,2.15,j===1);
   // A pair of offering tables and red railings.
   box(i*5.21,h+1.58,86.74,4.672,.095,.12,red);
   for(let m=0;m<11;m++)box(i*(3.05+m*.431),h+1.18,86.74,.075,.775,.079,red)
  }
  box(0,h+4.369,87.141,7.342,.275,.317,red);
  tileRoof(0,h+4.497,86.663,8.08,4.38,1.093,0x315159,true);
  // Offering box, large bronze bell, wooden plaque rack
  box(0,h+1.192,87.495,2.32,.728,1.05,wood);block(0,87.495,2.32,1.05,h+.78,h+1.47);
  for(let j=-3;j<=3;j++)box(0,h+1.63,87.495+j*.146,2.41,.12,.094,darkWood);
  for(let j=-1;j<=1;j++){
   let x=.83*j;
   ball(x,h+3.842,87.269,.259,.281,.258,0xc49145,8);
   for(let i=0;i<12;i++)tube([x,h+3.601-i*.147,87.247],[x,h+3.432-i*.147,87.247],.046,i%2?0xffedc5:0xb23624,5)
  }
  if(kit.sign) kit.sign(0,h+1.202,86.959,'奉　納',1.34,.377,'#603b25','#ffd89b',PI);
  for(let d of [-1,1]){
   box(10+d*1.938,h+1.173,83,.167,2.34,.18,wood);
   block(10+d*1.938,83,.16,.176,h,h+2.34)
  }
  tileRoof(10,h+2.31,83,4.95,1.15,.543,tile,true);
  for(let j=0;j<3;j++){
   const y=h+.68+.512*j;
   box(10,y+.15,83,3.941,.086,.15,darkWood);
   for(let i=-5;i<=5;i++){
    let x=10+i*.318;box(x,y-.101,82.91,.287,.216,.046,pick([0xd8a261,0xc58b58,0xf6c47d]),0,0,R(-.14,.14));
    tube([x,y+.016,82.91],[x,y+.205,82.96],.008,0x9d3c22,4)
   }
  }
  for(let x of [-11,11])for(let z of [75.5,88.4,97.7])plant(x,z,R(9,16),z<85?'pink':'pine');
  signpost(-4.5,78.5,'水鏡見晴台',PI)
 }
 function boat(x,z,d,heading,sail=true){
  const c=cos(heading),s=sin(heading),k=d/6.8;
  const P=(u,v,w)=>[x+k*(u*c+w*s),W+v*k,z+k*(-u*s+w*c)];
  const B=(u,v,w,a,b,c,m)=>box(...P(u,v,w),a*k,b*k,c*k,m,heading);
  let C=pick([0xc05836,0x387982,0x35597a,0xf4debe]);
  for(let side of [-1,1]){
   let old;
   for(let j=0;j<=14;j++){
    const t=j/14,l=(1-1.94*t),a=(1.15-.275*t)*(1-l*l),o=side*a,z=t*6.8-3.4;
    const top=P(o,.493+.342*l*l,z),mid=P(o*.93,.295+.21*l*l,z),low=P(o*.637,-.18,z);
    if(old){
     face(0xffeed8,old[0],top,mid,old[1]);face(C,old[1],mid,low,old[2]);
     tube(old[0],top,.049*k,darkWood,4)
    }
    old=[top,mid,low]
   }
  }
  for(let j=-1;j<=1;j++)B(0,.381,j*1.71,j?1.267:1.828,.083,.351,wood);
  if(sail){
   tube(P(0,.31,0),P(0,6.55,0),.067*k,0x806449,7,.045*k);
   for(let side of [-1,1])for(let j=0;j<6;j++){
    const p=(t,u)=>P(.264*sin(PI*t)*u,.985+t*5.19,side*(.091+u*(1-t)*2.641));
    face(j===2?C:0xfff1d5,p(j/6,0),p(j/6,1),p((j+1)/6,1),p((j+1)/6,0))
   }
   face(0xf25335,P(0,6.535,0),P(0,6.03,0),P(0,6.328,-1.228))
  }
 }
 function harbor(){
  platform(0,.83,-4,3.94,23.41,0x764630);
  platform(0,.834,-17.677,23.16,3.924,0x744632);
  for(let i=-1;i<=1;i+=2){
   for(let j=0;j<7;j++){
    const z=6.45-j*3.48,x=1.77*i;
    tube([x,-1.183,z],[x,1.649,z],.095,darkWood,7);
    tube([x,1.54,z],[x,1.726,z],.117,brass,7);
    if(j!==6){
     for(let k=0;k<6;k++){
      const a=u=>[x,1.453-u*(1-u)*.947,z-u*3.48];
      tube(a(k/6),a((k+1)/6),.023,0xdfbb86,5)
     }
    }
   }
   for(let j=-1;j<=1;j++){
    let z=-8.04+j*3.17;
    boat(i*6.13,z,5.992,PI/2+.086*j,false);
    for(let a of [-1,1])tube([i*4.86,-.389,z+a*1.121],[i*4.86,.989,z+a*1.121],.075,darkWood,7)
   }
  }
  for(let d of [[-12,-39,7.34,.68],[30,-31,8.74,-1.297],[42,-53,9.237,.313],[14,-76,6.39,-1.14],[-49,-24,6.3,.28]])boat(...d);
  // Tiny lake islet and the distant red gateway.
  torii(-47,-48,.215,1.32);
  for(let [x,z] of [[-46,-59],[-49,-54],[-45,-55],[-47,-62]])plant(x,z,R(6,10),'pine');
  for(let i=0;i<20;i++)rocky(-47+6.*sin(i*.331),-58+7.89*cos(i*.331),R(.93,1.95));
  signpost(2.82,8.59,'水鏡桟橋')
 }
 function canal(){
  // Tile-capped white storehouses, dark timber posts and projecting grilles face the clear channel.
  for(let j=0;j<8;j++){
   let x=-11.086-8.8*j;
   footprint(x,17.54,8.4,8.4,6.815);
   box(x,F+2.642,17.6,8.274,5.36,8.024,j%4?0xf1e7d3:0xe6cfb5);
   block(x,17.6,8.274,8.024,F-.12,F+6.72);
   box(x,F+.663,17.632,8.36,1.378,8.06,0x5f5043);
   for(let side of [-1,1]){
    const z=17.6+4.054*side;
    for(let i=-2;i<=2;i++){
     box(x+i*2.045,F+2.642,z,.117,5.313,.168,darkWood);
     if(i<2){
      const xx=x+(i+.5)*2.045;
      box(xx,F+3.94,z,1.114,1.153,.266,darkWood);
      box(xx,F+3.95,z+side*.144,.879,.985,.092,0x385364);
      for(let k=-2;k<=2;k++)box(xx+k*.143,F+3.93,z+side*.193,.049,1.04,.038,wood);
      box(xx,F+4.611,z,1.623,.089,.972,tile,0,.166*side)
     }
    }
    for(let y of [1.34,2.82,5.197])box(x,F+y,z,8.42,.139,.241,darkWood);
    box(x,F+1.37,z,1.924,2.742,.172,wood);
    for(let k=-4;k<=4;k++)box(x+k*.19,F+1.37,z+.104*side,.063,2.742,.06,darkWood);
    box(x,F+2.81,z+side*.43,3.19,.145,1.62,tile,0,.204*side);
    if(j%2===0)paperLamp(x+1.535,F+2.08,z+side*.55,.314)
   }
   tileRoof(x,F+5.344,17.6,8.77,9.04,1.84,tile,true)
  }
  if(kit.water)kit.water(-41,.46,25,70,1.891,0x248496);
  for(let side of [-1,1]){
   const z=25+1.038*side;
   box(-41,.34,z,70.23,.653,.283,0x6d7877);
   for(let k=0;k<50;k++)box(-6.72-k*1.399,.679,z,1.383,.083,.347,pick([0x949999,0xbeb59e,0x8f948e]));
   for(let k=0;k<10;k++)wild(-8-k*7.18,z+side*.229,.39)
  }
  deckBox(-41,25,70,2.447,.465);
  for(let x of [-11.08,-28.68,-46.28,-63.88]){
   for(let j=0;j<12;j++)box(x,.752,23.37+j*.297,2.364,.102,.283,planks[j%3]);
   deckBox(x,25,2.39,3.64,.804);
   for(let side of [-1,1]){
    for(let z of [23.37,25,26.64])box(x+side*1.081,1.104,z,.09,.677,.09,0x953a24);
    box(x+side*1.081,1.432,25,.112,.071,3.396,0xba432b)
   }
  }
  for(let x of [-20,-37.6,-55.2,-72.8]){
   plant(x,26.9,5.75,'willow',.71);leaves(x+1.2,26.62,.61,true)
  }
 }
 function lakeside(){
  path([[-86,10],[0,10],[82,10]],5.1,'#bab6a4');
  path([[-88,29],[0,29],[86,29]],4.62,'#8d8d88');
  path([[-77,27],[1,27]],1.82,'#b6b5a8');
  path([[-83,48],[-46,49],[-32,63],[-32,89],[-60,104],[-83,105],[-82,-40]],3.3,'#a2a09b');
  path([[77,-43],[86,2],[84,48],[55,50],[49,76],[50,104],[20,107],[-42,106]],3.3,'#b3ad93');
  path([[50,29],[50,102]],2.8);
  path([[-8,22],[82,22]],3.92,'#a7a199');
  path([[-43,29],[-43,47],[-39,61]],3.91,'#938e81');
  path([[77,26],[77,13],[67,-8],[77,-25],[69,-45]],3.12,'#ac9d83');
  path([[-83,8],[-71,-3],[-68,-11],[-81,-30]],2.57,'#aa9779');
  path([[0,5],[0,30]],5.21,'#bebcb2');
  for(let i=0;i<10;i++){
   let x=9.4+i*7.996;
   townHouse(x,16.42,6.85,6.71,i%3===1?1:2,0,i%3?4:5);
   if(i!==5)townHouse(x,25.52,6.842,4.05,1,PI,i%3?4:2)
  }
  for(let i=0;i<8;i++){
   for(let s of [-1,1]){
    let x=s*(12+i*9.28);
    townHouse(x,36.67,7.633,6.44,1+(i%3===1?1:0),PI,i%4<2?5:4);
    if(i%2)plant(x+4.183,31.89,6.2,'pink')
   }
  }
  for(let i=0;i<5;i++){
   let z=48.7+i*10.528;
   townHouse(-74.03,z,9.01,9.622,i%2+1,PI*.5,4);
   townHouse(-60.13,z,9.01,9.622,i%2+1,-PI*.5,4);
   for(let s of [-1,1])plant(-66.91+s*1.73,z+4.86,4.772,'green')
  }
  path([[-67.06,39.25],[-67.03,104]],4.52,'#b7ae9a');
  // Flowering embankment and the pond-side boardwalk.
  for(let i=-10;i<=10;i++)if(i!==0){
   let x=i*7.483;
   plant(x,7.301,R(5.3,8.25),i%3?'pink':'willow',.866);
   if(abs(i)<6)leaves(x-2.441,7.36,.584,true);
   if(i%2===0){
    const v=x+2.13;
    for(let k=0;k<4;k++)box(v,F+.396,7.5+.13*k,1.862,.085,.106,wood);
    for(let s of [-1,1])box(v+.744*s,F+.187,7.702,.084,.377,.484,trim)
   }
  }
  // Telephone lines follow the old shopping row, from one end of the street to the other.
  for(let i=-4;i<=4;i++){
   let x=i*17.44+5.88;
   tube([x,F,31.2],[x,7.54,31.2],.142,0x818681,8,.077);
   box(x,7.32,31.2,.106,.095,1.842,0x616c69);
   for(let j=-1;j<=1;j++)box(x,7.437,31.2+j*.738,.09,.231,.097,trim);
   if(i<4)for(let j=-1;j<=1;j++){
    let p=t=>[x+17.44*t,7.534-(1.69+.14*j)*t*(1-t),31.2+j*.738];
    for(let k=0;k<8;k++)tube(p(k/8),p((k+1)/8),.014,0x222538,4)
   }
  }
  canal();harbor();shrine();
  // The rice fields fill the east valley. Survey lines, waterways, raised ridges and early summer grass.
  for(let i=0;i<2;i++)for(let j=0;j<4;j++){
   let x=59.561+i*17.81,z=57.8+j*12.351;
   lawn.fillStyle='#626749';lawn.fillRect(x-8.461,z-5.877,16.922,11.754);
   lawn.fillStyle=i+j===2?'#609e81':'#81b884';lawn.fillRect(x-8.191,z-5.537,16.392,11.071);
   for(let k=-9;k<10;k++){
    lawn.fillStyle='#bed35e';lawn.fillRect(x+k*.829-.086,z-5.438,.224,10.83);
    for(let a=-8;a<=8;a++){
     const u=x+k*.829,v=z+a*.604;
     let h=terrain(u,v)-.042;
     card(3,u,h+.25,v,.879,.605,.53*sin(a+k),0,0,1.09);if(a%2)card(3,u,h+.245,v,.813,.58,1.21+.21*cos(a-k),0,0,1.02)
    }
   }
  }
  for(let j=0;j<235;j++){
   const a=j*TAU/235;let r=4;
   for(let q=1;q<102;q+=1)if(bay(sin(a)*q,cos(a)*q-52)<-.012)r=q;
   let x=(r+.17)*sin(a),z=(r+.17)*cos(a)-52;
   if(abs(x)<10&&z>0)continue;
   rocky(x,z,R(.76,2.11));if(j%7===1)plant(1.044*x,1.054*(z+52)-52,R(4,8),'pine')
  }
  for(let i=0;i<1000;i++){
   const x=R(-132,132),z=R(-134,129);
   if(bay(x,z)<4.65||((abs(x)<86&&z<40&&z> -16))||(abs(x)<22&&z>60&&z<102)|| (z>40&&((x< -51&&x> -83)||(x>50&&x<88))) || (abs(x)<7.1&&z>29&&z<76))continue;
   if(abs(x)<78 && z>31 && z<100)plant(x,z,R(5,12),pick(['green','pine','pine','green','pink']));
   else farTree(x,z,R(5.38,13))
  }
  return [['水镜见晴台',0,76.32,0,-4],['山上神社',0,77.33,180,-2],['千灯参道',0,29.61,180,13],['白壁水街',-8.29,28.98,-88,-6],['湖心栈桥',0,3.13,-7,-5],['泉町商店街',46.64,29.56,-94,-5],['暮色稻田',50.08,95.1,17,-8]]
 }


};
})();
