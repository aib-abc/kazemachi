// 青時雨 — a walkable interpretation of the measured Shinjuku Gyoen site.
// Terrain, roof fit and tree distribution: Tokyo Metropolitan Government,
// survey tile 09LD1761 (CC BY 4.0), processed by 2youg1/ame-garden. See NOTICE.md.
window.ameWorld=async function(k,s){
 'use strict';
 const T=THREE,V=T.Vector3,C=T.Color,{root,box,tube,block,ball,sheet,palette,random:r}=k;
 const {min,max,abs,cos,sin,hypot,atan2,floor,PI}=Math,tau=PI*2,rad=PI/180;
 const rand=(a,b)=>a+(b-a)*r(),choose=a=>a[floor(r()*a.length)],sat=x=>min(1,max(0,x));
 const smooth=(a,b,x)=>{x=sat((x-a)/(b-a));return x*x*(3-2*x)};
 const angle=-24.597*rad,ca=cos(angle),sa=sin(angle);
 const live=o=>{o.userData.live=true;root.add(o);return o};
 const times=[],clock={value:0},rain={value:1};
 const blockAt=(x,z,w,d,bot,top)=>block(ca*x+sa*z,ca*z-sa*x,w,d,bot,top,angle);
 function pavilion(plinth){
   const site=new T.Group();root.add(site);site.rotation.y=angle;
   const timber=Land.tex(512,128,(ctx,w,h)=>{
     ctx.fillStyle='#895134';ctx.fillRect(0,0,w,h);
     for(let i=0;i<580;i++){
       const x=rand(-140,520),y=r()*h;
       ctx.strokeStyle=choose(['#341e143a','#522d2028','#d5936534','#deb18930']);
       ctx.lineWidth=rand(.2,1.7);ctx.beginPath();ctx.moveTo(x,y);
       ctx.quadraticCurveTo(x+85,y+rand(-3,3),x+rand(80,330),y);ctx.stroke()
     }
     for(let i=0;i<6;i++){
       const x=r()*w,y=r()*h;
       for(let j=1;j<5;j++){
         ctx.strokeStyle='#48281d48';ctx.beginPath();ctx.ellipse(x,y,j*rand(6,8),j*1.4,0,0,tau);ctx.stroke()
       }
     }
   });
   const wood=new T.MeshLambertMaterial({map:timber}),deep=0x502d25,bronze=0x9d7448,verdigris=0x4e716e;
   const B=(...a)=>{let [x,y,z,w,h,d,c=wood,yaw=0,rx=0,rz=0]=a;return box(x,y,z,w,h,d,c,yaw,rx,rz,site)};
   const local=o=>{site.add(o);return o};
   const bar=(p,q,diam,c=wood,sides=6)=>local(tube(p,q,diam,c,sides));
   const roof=u=>3.9148-.229851*abs(u);
   B(0,plinth-.156,0,6.5,.25,6.5,0x524d47);
   for(let i=-16;i<16;i++)for(let j=-16;j<16;j++){
     let x=(i+.5)*.202,z=(j+.5)*.202,edge=i===-16||i===15||j===-16||j===15;
     const f=smooth(0,3.7,hypot(x,z)),col=new C(edge?0x9b9484:choose([0xb08068,0xa97459,0xb18269,0xb88469,0xaa7c66]));
     B(x,plinth-.025,z,.197,.052,.197,col.multiplyScalar(.59+.43*f).getHex())
   }
   for(let i=0;i<4;i++){
     const a=i*PI/2,u=cos(a),v=sin(a),post=1.86;
     B(v*3.28,plinth-.119,u*3.28,6.66,.14,.106,0x858075,a);
     for(const [run,w,y,h,c] of [[1.86,4.54,2.88,.2,wood],[1.84,4.76,3.04,.125,deep],[2.85,5.75,3.149,.128,wood],[2.924,5.85,3.192,.052,verdigris]]){
       B(v*run,y,u*run,w,h,.145,c,a)
     }
     const x=post*(u+v),z=post*(u-v);
     B(x,plinth+.125,z,.325,.25,.325,0x797878);
     B(x,plinth+.268,z,.29,.05,.29,0xa9a698);
     B(x,(plinth+3.23)*.5,z,2.71-plinth,.218,.218,wood,a,0,PI/2);
     B(x,plinth+.336,z,.232,.089,.232,0x435251);
     B(x,2.74,z,.336,.09,.336,deep);B(x,2.65,z,.279,.104,.279,wood);
     blockAt(x,z,.267,.267,plinth,2.95);
     for(const d of [-1,1]){
       let ad=a+(d===1?PI/2:0),dx=cos(ad),dz=-sin(ad);
       B(x-.28*dx,2.53,z-.28*dz,.755,.115,.137,wood,ad,0,-.74);
       B(x-.111*dx,2.35,z-.111*dz,.042,.052,.18,bronze,ad);
       B(x-.55*dx,2.81,z-.55*dz,.055,.056,.214,bronze,ad);
     }
     // Each roof face follows the measured slope. Overlapping courses,
     // folded copper edge strips and exposed soffit rafters catch grazing light.
     const tilt=Math.atan(.229851);
     for(let j=0;j<29;j++){
       const t=(j+.5)*.1;
       B(v*t,roof(t)-.029,u*t,2*t+.101,.063,.104,choose([0x3e544f,0x455c55,0x49635d,0x445956]),a,tilt);
       B(v*t,roof(t)-.089,u*t,2*t+.103,.058,.103,j%2?0x734331:0x744731,a,tilt);
       const q=t+.048;
       B(v*q,roof(q)+.002,u*q,2*q,.012,.014,0x758679,a,tilt)
     }
     for(let j=-10;j<=10;j++){
       const shift=.262*j,start=abs(shift)+.044,t=(2.91+start)*.5;
       B(v*t+u*shift,roof(t)-.168,u*t-v*shift,.064,.098,(2.91-start)/cos(tilt),wood,a,tilt);
       B(v*2.93+u*shift,3.076,u*2.93-v*shift,.065,.076,.012,0xac7451,a)
     }
     bar([0,3.9148,0],[2.938*(v+u),roof(2.938),2.938*(u-v)],.057,verdigris,8);
     // Two perpendicular runs form a continuous L-shaped bench.
     if(i===0||i===1){
       const bench=(t,h,q,w,d,l,c)=>B(t*u+q*v,plinth+h,-t*v+q*u,w,d,l,c,a);
       let center=i===0?.03:.25,width=i===0?3.41:2.95;
       for(let j=0;j<5;j++){
         const q=1.21+j*.104;bench(center,.444,q,width,.074,.095,wood);
         bench(center,.478,q-.046,width,.007,.006,0xb6744e);
         for(let p of [-1.02,.06,1.15]){
           const t=center+p;
           bar([t*u+q*v,plinth+.478,-t*v+q*u],[t*u+q*v,plinth+.486,-t*v+q*u],.011,0x46362d,8)
         }
       }
       for(let p of [-1.02,.06,1.15]){
         bench(center+p,.358,1.418,.111,.098,.566,deep);
         for(let q of [1.26,1.58]){
           bench(center+p,.179,q,.1,.332,.106,wood);
           bench(center+p,.044,q,.148,.084,.144,0x494545)
         }
       }
       blockAt(center*u+1.42*v,-center*v+1.42*u,width*(i?0:1)+.52*i,.52*(i?0:1)+width*i,plinth,plinth+.48)
     }
   }
   blockAt(0,0,5.81,5.81,3.04,3.29);
   B(0,3.895,0,.33,.074,.33,verdigris);
   bar([0,3.907,0],[0,4.02,0],.105,0x456058,10);
   local(ball(0,4.03,0,.078,.092,.078,bronze,10));
 }
 // Render a low-resolution reflection when the viewpoint changes. Reproject
 // the last image between updates, letting the water shader move independently.
 function impound(){
   const size=s.pref.quality?384:192,rt=new T.WebGLRenderTarget(size,size/2);
   const eye=new T.PerspectiveCamera(),vp=new T.Matrix4(),v=new V(),origin=new V(1e6,0,0),facing=new V();
   const clip=new T.Vector4(),far=new T.Vector4(),light={value:1};
   const shader=new T.ShaderMaterial({uniforms:{rain,time:clock,bounce:{value:rt.texture},vp:{value:vp},light},
     transparent:true,depthWrite:false,
     vertexShader:`varying vec3 world;
     void main(){vec4 p=modelMatrix*vec4(position,1.);world=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
     fragmentShader:`uniform float time,rain,light;uniform sampler2D bounce;uniform mat4 vp;varying vec3 world;
     float hash(vec2 p){vec3 v=fract(p.xyx*vec3(.1219,.3131,.2107));v+=dot(v,v.yzx+23.71);return fract((v.x+v.y)*v.z);}
     vec3 drop(vec2 p,float t){
       vec2 id=floor(p);float rand=hash(id);vec2 q=fract(p)-.5+.26*vec2(hash(id+1.),rand)-.13;
       float phase=fract(t+rand),d=length(q),u=phase*.37-d;
       float a=(1.-phase)*(1.-phase)*smoothstep(-.025,.007,u)*(1.-smoothstep(.01,.14,u));
       return vec3(q*.65*cos(u*147.),sin(u*136.))*a;
     }
     void main(){
       vec3 gaze=normalize(cameraPosition-world);
       vec2 p=world.xz;
       float t=time*.82;
       vec3 splashes=(drop(p*1.4,t*1.82)+drop(p*1.13+57.,t*1.34))*rain;
       vec2 n=sin(p.xy*vec2(7.,9.)+t*2.8+sin(p.yx*3.6+t))*.32+sin(p.yx*21.+t*4.3)*.16;
       vec4 proj=vp*vec4(world,1.);
       vec2 uv=.5+.5*proj.xy/max(.0001,proj.w);
       vec2 jitter=(n+splashes.xy*15.)*vec2(.006,.022);
       vec3 refl=texture2D(bounce,clamp(uv+jitter,.004,.996)).rgb;
       float br=dot(refl,vec3(.24,.61,.15));
       vec3 c=mix(vec3(.013,.155,.145)*light,refl*vec3(.62,.89,.87),.67+.24*pow(1.-abs(gaze.y),3.));
       c+=vec3(.37,.65,.65)*max(0.,splashes.z)*light+smoothstep(.31,.54,n.y)*.047*light;
       c*=1.+min(0.,splashes.z)*.47;
       gl_FragColor=vec4(c,clamp(1.-gaze.y*.54+.4*abs(splashes.z),.48,.95));
       #include <colorspace_fragment>
     }`});
   const pond=live(new T.Mesh(new T.PlaneGeometry(144,144),shader));
   pond.rotation.x=-PI/2;pond.position.z=-8;pond.renderOrder=1;
   let next=0,lastWeather='';
   times.push(t=>{
     const {cam,scene,renderer}=s.api;
     light.value=s.weather==='night'?.36:s.weather==='rain'?.77:1;
     cam.getWorldDirection(v);
     if(t<next&&s.weather===lastWeather&&v.dot(facing)>.91)return;
     next=t+(s.pref.quality?.09:.23);
     if(cam.position.distanceToSquared(origin)<.016&&v.dot(facing)>.9994&&lastWeather===s.weather)return;
     lastWeather=s.weather;origin.copy(cam.position);facing.copy(v);
     eye.copy(cam,false);eye.position.y=-max(.045,eye.position.y);
     v.y=-v.y;eye.lookAt(v.add(eye.position));eye.updateMatrixWorld(true);
     // The water surface replaces the near plane, clipping submerged geometry.
     const a=eye.projectionMatrix,e=a.elements;
     clip.set(0,1,0,-.003).applyMatrix4(eye.matrixWorld.clone().transpose());
     far.set(Math.sign(clip.x),Math.sign(clip.y),1,1).applyMatrix4(a.clone().invert());
     const d=far.dot(clip);
     if(d>.01){
       clip.multiplyScalar(2/d);e[2]=clip.x;e[6]=clip.y;e[10]=clip.z+1;e[14]=clip.w;
       eye.projectionMatrixInverse.copy(a).invert()
     }
     vp.multiplyMatrices(a,eye.matrixWorldInverse);
     const old=renderer.getRenderTarget(),shadow=renderer.shadowMap.needsUpdate;
     pond.visible=false;renderer.shadowMap.needsUpdate=false;
     try{renderer.setRenderTarget(rt);renderer.render(scene,eye)}
     finally{renderer.setRenderTarget(old);renderer.shadowMap.needsUpdate=shadow;pond.visible=true}
   });
   return ()=>rt.dispose()
 }
 function koi(x,z,count){
   for(let i=0;i<count;i++){
     const body=live(new T.Group()),gold=choose([0xff692c,0xe83722,0xffad14]);
     const put=o=>{body.add(o);return o};
     put(ball(0,0,.027,.066,.081,.217,i%2?gold:0xfff3cc,10));
     put(ball(0,.038,-.105,.054,.033,.067,gold,8));
     put(ball(.01,.058,.077,.044,.025,.075,i%2?0x813e26:gold,8));
     const tail=put(ball(0,0,.22,.022,.07,.069,0xffbd76,7));
     for(let q of [-1,1]){
       put(ball(q*.04,.015,-.132,.008,.008,.009,0x2f1d1b,6));
       put(ball(q*.075,-.022,.02,.051,.008,.044,0xf9e3ab,7)).rotation.z=q*.37
     }
     body.scale.setScalar(rand(.71,1.31));
     const w=rand(.13,.36),a=rand(0,tau),radius=rand(.71,1.89),h=rand(-.21,-.13);
     times.push(t=>{
       const m=t*w+a;
       body.position.set(x+radius*cos(m),h+.033*sin(m*2.4),z+.58*radius*sin(m));
       body.rotation.y=atan2(sin(m),-.58*cos(m))+.063*sin(9*t+a);
       tail.position.x=.038*sin(9*t+a);tail.rotation.y=.65*sin(9*t+a)
     })
   }
 }
 const [data,trees]=await Promise.all(['ame','ame-crown'].map(async name=>realmInflate(await realmBytes('realms/'+name+'.bin'))));
 const n=new DataView(data).getUint32(0,true),[dx,x0,z0]=new Float32Array(data,4,3),grid=new Float32Array(data,16);
 function sample(x,z,c=0){
   const i=min(n-1.001,max(0,(x-x0)/dx)),j=min(n-1.001,max(0,(z-z0)/dx));
   const a=floor(i),b=floor(j),f=i-a,g=j-b,l=(a+n*b)*4+c,h=l+n*4;
   return (1-g)*((1-f)*grid[l]+f*grid[l+4])+g*((1-f)*grid[h]+f*grid[h+4])
 }
 const crown=new TextDecoder().decode(trees).trim().split(/\r?\n/).map(row=>row.trim().split(/\s+/).map(Number));
 const plinth=sample(0,0)+.028;
 const bankY=(x,z)=>{const t=smooth(3.32,4.64,inner(x,z));return (1-t)*(plinth-.13)+t*sample(x,z)};
 const pondDistance=(x,z)=>sample(x,z,1),road=(x,z)=>sample(x,z,2);
 const inner=(x,z)=>max(abs(x*ca-z*sa),abs(x*sa+z*ca));
 const canopy=new Map();
 for(const [x,y,z,amount,exposure] of crown){
   if(!Number.isFinite(x+y+z)||hypot(x,z)<8.3||pondDistance(x,z)<.25||road(x,z)<.6)continue;
   const id=floor((x+2)/6.4)*512+floor((z+3)/6.4),cur=canopy.get(id);
   if(!cur||cur[1]<y)canopy.set(id,[x,y,z,amount,exposure])
 }
 const moss=Land.tex(n,n,(ctx,w,h)=>{
   const img=ctx.createImageData(w,h),pixels=img.data;
   for(let i=0;i<w*h;i++){
     const j=i*4,x=i%w,z=floor(i/w),bank=grid[j+1],trail=grid[j+2];
     const motif=13*sin(x*.123+sin(z*.054))+8*cos(z*.162-x*.016)+rand(-15,15),q=1-smooth(-.11,.12,trail+motif*.0019),u=smooth(.08,1.57,bank);
     pixels[j]=(44+51*u)*(1-q)+q*179+motif;
     pixels[j+1]=(78+58*u)*(1-q)+q*161+.83*motif;
     pixels[j+2]=(61+6*u)*(1-q)+q*133+.67*motif;
     pixels[j+3]=255
   }
   ctx.putImageData(img,0,0);
   ctx.setTransform(1/dx,0,0,1/dx,-x0/dx,-z0/dx);
   function shade(x,z,w,alpha){
     const g=ctx.createRadialGradient(x,z,0,x,z,w);
     g.addColorStop(0,'rgba(3,24,31,'+alpha+')');g.addColorStop(1,'rgba(1,33,26,0)');
     ctx.fillStyle=g;ctx.fillRect(x-w,z-w,w*2,w*2)
   }
   for(const [x,y,z]of canopy.values()){shade(x,z,2.3,.55);shade(x+1.6,z+1.2,min(8,y*.48),.31)}
   shade(0,0,5.4,.78);
   for(let i=0;i<3300;i++){
      const x=rand(-72,72),z=rand(-72,72);if(road(x,z)>.4)continue;
      ctx.fillStyle=choose(['#f8d68a82','#68563391','#3c6c419b']);ctx.beginPath();ctx.ellipse(x,z,rand(.05,.12),.032,r()*PI,0,tau);ctx.fill()
   }
 });
 moss.wrapS=moss.wrapT=T.ClampToEdgeWrapping;
 const extent=dx*(n-1),side=Math.round(extent/.5),geo=new T.PlaneGeometry(extent,extent,side,side);
 geo.rotateX(-PI/2);geo.translate(x0+extent/2,0,z0+extent/2);
 const coords=geo.attributes.position;
 for(let i=0;i<coords.count;i++)coords.setY(i,bankY(coords.getX(i),coords.getZ(i)));
 geo.computeVertexNormals();
 const bank=live(new T.Mesh(geo,new T.MeshLambertMaterial({map:moss})));
 bank.receiveShadow=true;
 k.shelter=(x,y,z)=>{const d=inner(x,z);return d<2.91&&y<3.9148-d*.229851};
 pavilion(plinth);
 // The measured square transitions to a fictional, quiet perimeter grove.
 const outerHeight=(x,z)=>{
   const q=smooth(71.94,81,max(abs(x+.0625),abs(z+8.0625)));
   return bankY(x,z)*(1-q)+q*(1.9+sin(x*.116)*.61+cos(z*.08)*.8)
 };
 const border=[],faces=[];
 for(let f=0;f<4;f++){
   const q=cos(f*PI/2),b=sin(f*PI/2);
   for(let d=0;d<=16;d++)for(let j=0;j<=side;j++){
     const width=extent/2+d*(1.6+d*.35),a=width*(j*2/side-1);
     const x=q*a+b*width-.0625,z=q*width-b*a-8.0625,idx=border.length/3;
     border.push(x,outerHeight(x,z),z);
     if(d&&j)faces.push(idx,idx-side-1,idx-1,idx-1,idx-side-1,idx-side-2)
   }
 }
 const frame=new T.BufferGeometry();frame.setAttribute('position',new T.Float32BufferAttribute(border,3));frame.setIndex(faces);frame.computeVertexNormals();
 live(new T.Mesh(frame,new T.MeshLambertMaterial({color:0x617e45,side:T.DoubleSide})));
 for(let j=0;j<97;j++){
   const a=j*2.401,x=sin(a),z=cos(a),d=rand(78,99)/max(abs(x),abs(z));
   k.tree(x*d,outerHeight(x*d,z*d),z*d,rand(8,17),j%3?'green':'pine',1.39)
 }
 for(let j=0;j<21;j++){
   const a=rand(.33,2.55),x=sin(a)*rand(129,169),z=-cos(a)*rand(129,168),h=rand(14,58);
   box(x,h*.5,z,rand(9,18),h,rand(11,17),choose([0x708a95,0x748ca7,0x8e999b]));
   box(x,h+1.1,z,5,2.2,5,0x637989)
 }
 const dispose=impound();
 // Shape the canopy from observed treetop samples. Open, lower branches
 // of near maples use finer silhouettes and a third layer of young leaves.
 for(const [x,y,z]of canopy.values()){
   const base=sample(x,z),h=min(24,y-base);if(h<3.6)continue;
   const begin=root.children.length;
   k.tree(x,base,z,h,r()>.25?'green':'pine',min(1.31,12/h));
   for(let i=begin;i<root.children.length;i++){
     const o=root.children[i];
     if(o.geometry.type==='CylinderGeometry'){
       o.scale.x*=.58;o.scale.z*=.58
     }
   }
   if(road(x,z)>1.1)for(let j=0;j<6;j++){
     const a=j*2.4;sheet(x+cos(a),base+.48,z+sin(a),2.64,1.76,palette.green,a,-.5)
   }
 }
 const leaflet=Land.tex(256,256,(ctx)=>{
   for(let i=0;i<175;i++){
     const a=r()*tau,j=rand(0,107),x=128+cos(a)*j,z=128+sin(a)*j;
     ctx.save();ctx.translate(x,z);ctx.rotate(r()*tau);ctx.scale(rand(.45,1),rand(.56,1.09));
     ctx.fillStyle=choose(['#13634d','#76ab42','#b0c94f','#3c8640','#578b39','#549950']);
     ctx.beginPath();ctx.moveTo(0,0);
     for(let l=-3;l<=3;l++){
       const u=l*.631,q=18-3*abs(l);
       ctx.lineTo(sin(u)*q*1.54,-cos(u)*q*1.54);
       ctx.lineTo(sin(u+.18)*q*.79,-cos(u+.18)*q*.79);
       ctx.lineTo(sin(u+.33)*q*.45,-cos(u+.33)*q*.45)
     }
     ctx.closePath();ctx.fill();ctx.restore()
   }
 });
 const leaf=new T.MeshLambertMaterial({map:leaflet,side:T.DoubleSide,alphaTest:.44});
 leaf.userData.foliage=1;
 function maple(x,z,scale=1){
   let y=sample(x,z),b=[x+.27*scale,y+1.78*scale,z+.24*scale];
   tube([x,y-.035,z],b,.173*scale,0x443630,9,.12*scale);
   block(x,z,.19,.19,y,y+1.55);
   for(let j=0;j<8;j++){
     let a=j*2.4,p=[b[0]+1.27*scale*cos(a),b[1]+(.82+j*.26)*scale,b[2]+1.27*scale*sin(a)];
     tube(b,p,.078*scale,0x463830,7,.032*scale);
     for(let m=0;m<4;m++){
       let u=a+(m-1.5)*.66,t=rand(.6,1.7)*scale,c=[p[0]+cos(u)*t,p[1]+rand(.26,.97),p[2]+sin(u)*t];
       tube(p,c,.031*scale,0x4f3b26,5,.009*scale);
       for(let l=0;l<3;l++)sheet(c[0],c[1],c[2],2.43*scale,1.97*scale,leaf,u+l*1.3,rand(-1.36,-.35))
     }
   }
 }
 // Herbaceous leaves, iris petals and azalea stamens share one draw call.
 const botany=[],colors=[],tint=new C();
 function petal(a,b,c,color){
   botany.push(...a,...b,...c);tint.set(color);
   for(const light of [.49,.89,1.15])colors.push(tint.r*light,tint.g*light,tint.b*light)
 }
 function blossom(x,y,z,w,purple){
   for(let j=0;j<5;j++){
     const a=j*tau/5,dx=cos(a)*w,dz=sin(a)*w,c=purple?choose([0x8672e7,0xb4a6ff,0x8c6eda]):choose([0xee539b,0xff96cc,0xff88b0]);
     const base=[x,y,z],p=[x+dx*.61-dz*.36,y+w*.42,z+dz*.61+dx*.36],q=[x+dx*.61+dz*.36,y+w*.42,z+dz*.61-dx*.36];
     const tip=[x+dx,y+rand(-.24,.85)*w,z+dz];
     petal(base,q,p,c);petal(p,q,tip,c);
     petal(base,[x-dz*.18,y+w*.34,z+dx*.18],[x+dx*.41,y+w*.37,z+dz*.41],0xffda63)
   }
 }
 function flowerBed(x,z,purple){
   const y=sample(x,z);
   if(purple){
     for(let i=0;i<17;i++){
       const a=i*2.4,l=rand(.16,.44),w=rand(.025,.06),u=cos(a),v=sin(a),h=rand(.32,.71);
       const p=[x+u*l*.55-v*w,y+h*.69,z+v*l*.55+u*w],q=[p[0]+2*v*w,p[1],p[2]-2*u*w];
       const c=choose([0x69a338,0x437f3b,0x85b940]);
       petal([x,y-.16,z],p,q,c);petal(p,q,[x+u*l,y+h,z+v*l],c)
     }
     for(let j=0;j<4;j++){
       const u=x+rand(-.21,.21),v=z+rand(-.21,.21),h=y+rand(.42,.72);
       tube([x,y,z],[u,h,v],.007,0x749c43,4);blossom(u,h,v,.108,true)
     }
   }else{
     for(let i=0;i<5;i++)sheet(x,y+.32,z,1.29,.78,palette.green,i*1.62,-.2*i);
     for(let i=0;i<19;i++){
       const a=r()*tau,q=rand(.1,.52);blossom(x+q*sin(a),y+.72-q*.45+rand(-.06,.05),z+q*cos(a),rand(.047,.086),false)
     }
   }
 }
 for(let j=0;j<15500;j++){
   const x=rand(-67,67),z=rand(-68,68),distance=pondDistance(x,z);
   if(inner(x,z)<3.58||road(x,z)<.14)continue;
   if(distance>-.46&&distance<.56){
     const h=rand(.21,.62);let rock=ball(x,sample(x,z)-.1,z,h*1.16,h*.79,h,choose([0x52594a,0x73736b,0x767e66,0x485355]),6);
     rock.rotation.set(rand(-.5,.5),r()*tau,rand(-.4,.4));
     if(r()<.48)ball(x,sample(x,z)+h*.46,z,h,.11,h*.8,0x5c803f,6)
   }
   if(distance>.09&&distance<1.93&&r()<.6)flowerBed(x,z,distance<.93)
 }
 const flora=new T.BufferGeometry();
 flora.setAttribute('position',new T.Float32BufferAttribute(botany,3));
 flora.setAttribute('color',new T.Float32BufferAttribute(colors,3));flora.computeVertexNormals();
 const foliageMat=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
 foliageMat.userData.botanical=true;live(new T.Mesh(flora,foliageMat)).receiveShadow=true;
 const decks=[];
 function arch(x,z,X,Z){
   const span=hypot(X-x,Z-z),a=atan2(X-x,Z-z);
   const u=sin(a),v=cos(a),start=sample(x,z)+.05,end=sample(X,Z)+.05;
   const point=(d,h,b=0)=>[x+d*u+b*v,h,z+d*v-b*u];
   const top=d=>{let f=sat(d/span);return start*(1-f)+end*f+.95*4*f*(1-f)};
   decks.push((px,pz)=>{
     const d=(px-x)*u+(pz-z)*v,b=(px-x)*v-(pz-z)*u;
     return d>=0&&d<=span&&abs(b)<1.18?top(d):-Infinity
   });
   const n=Math.ceil(span/.57),w=span/n;
   for(let j=0;j<n;j++){
     const p=j*w,q=p+w,d=p+.5*w,pitch=atan2(top(p)-top(q),w);
     const col=choose([0x988e78,0x958e7b,0x8e8b79,0x938f7e]);
     box(...point(d,top(d)-.19),2.41,.36,w/cos(pitch)+.015,col,a,pitch);
     box(...point(d,top(d)-.029),2.49,.065,w/cos(pitch)-.01,0xb5ad96,a,pitch);
     for(let sign of [-1,1]){
       const b=sign*1.124;
       box(...point(d,top(d)+.046,b),.19,.098,w/cos(pitch),0x807b70,a,pitch);
       for(let y of [.295,.663])box(...point(d,top(d)+y,b),.103,.108,w/cos(pitch)+.014,y>.5?0x9c997e:0x77786d,a,pitch);
       if(j%2===0){
         box(...point(d,top(d)+.394,b),.176,.792,.185,0x969381,a);
         box(...point(d,top(d)+.819,b),.205,.067,.204,0xb5aa8e,a);
         ball(...point(d,top(d)+.893,b),.078,.074,.078,0x899274,7)
       }
     }
   }
   for(let d of [span*.22,span*.78])for(let sign of [-1,1]){
     const h=top(d)-.24;
     box(...point(d,.5*h-.98,sign*.794),.48,h+2,.51,0x6e7368,a);
     box(...point(d,h-.24,sign*.794),.59,.156,.75,0x96907b,a)
   }
 }
 // Small intermittent streams visible from the benches and the approach.
 function gutter(){
   const beads=new T.InstancedMesh(new T.SphereGeometry(1,5,4),new T.MeshBasicMaterial({color:0xceeeee,transparent:true,opacity:.79}),96);
   live(beads);beads.frustumCulled=false;
   const temp=new T.Object3D();
   times.push(t=>{
     beads.visible=!!rain.value;if(!beads.visible)return;
     for(let i=0;i<96;i++){
       let a=angle+(i%4)*PI/2,d=2.975,q=sin(i*14.333)*2.87,phase=(i*.61547+t*.95)%1;
       temp.position.set(sin(a)*d+cos(a)*q,3.12-phase**2*2.54,cos(a)*d-sin(a)*q);
       temp.scale.set(.008,.01+phase*.055,.008);temp.updateMatrix();beads.setMatrixAt(i,temp.matrix)
     }
     beads.instanceMatrix.needsUpdate=true
   })
 }
 gutter();
 maple(-5.32,-.94,1.19);maple(5.36,.24,1.04);maple(12.86,-6.83,1.4);
 maple(-12.8,-15,1.58);maple(-6.5,-21.3,1.16);
 koi(1,-12,5);koi(-3.46,-11.4,3);koi(5.3,-13.24,3);koi(-26,-32,4);
 arch(7.57,.97,13.79,-1.74);
 const ground=(x,z)=>{
   let y=inner(x,z)<=3.32?plinth:max(0,outerHeight(x,z));
   for(const getY of decks)y=max(y,getY(x,z));return y
 };
 const look=(label,x,z,u,v,pitch=-5,y)=>[label,x,z,atan2(u-x,z-v)/rad,pitch,y??ground(x,z),y!=null];
 const spots=[
   look('檐前细雨',3,-6.5,-.6,0,-4),
   look('休憩亭',0,0,2,-8,4),
   look('池上石桥',6.86,1.29,14,-1.82,-5),
   look('花菖蒲岸',-9.18,-5.36,1,-1,-4),
   look('锦鲤浅湾',1,-11.2,0,-6,-27),
   look('林梢望远',13,-28,0,0,-32,19)
 ];
 return {spots,ground,arena:[0,0,-16,90,14],dispose,fog:.009,update(dt,t){
   clock.value=t;rain.value=+(s.weather==='rain');
   for(const f of times)f(t)
 }}
};
