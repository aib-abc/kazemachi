/* 风见町 · 火輪 / 川浪 / 蒼龍 / 星雷
   Standalone Three.js spell layer. Local -Z is the aim axis. All distances in metres.
   Geometry, seals and simulation are generated locally. No asset or render-pass dependencies. */
(function () {
'use strict';
const T = window.THREE, V = T.Vector3, PI = Math.PI, TAU = 2*PI;
const sin = Math.sin, cos = Math.cos, max = Math.max, min = Math.min;
const sat=x=>min(1,max(0,x)), ease=x=>sat(x)**2*(3-2*sat(x)), step=(a,b,t)=>ease((t-a)/(b-a));
const up = new V(0,1,0), right = new V(1,0,0);
const cfg={
 fire:   {time:2.15, launch:.37, hit:1.46, span:6.7, width:.61, colors:[0x9c1a21,0xff511e,0xffb428,0xffffcf]},
 water:  {time:2.45, launch:.38, hit:1.57, span:7.8, width:.72, colors:[0x1653bb,0x148aff,0x27e5ff,0xf2ffff]},
 dragon: {time:5.1, launch:.27, hit:4.26, span:12.4, width:.465, colors:[0x163e92,0x0285cc,0x21edff,0xe4ffff]},
 storm:  {time:2.8, launch:.48, hit:1.88, span:7.5, width:.56, colors:[0x48259d,0x8652ff,0xe4aeff,0xffffee]}
};
const col=c=>new T.Color(c);
const set3=(arr,i,x,y,z)=>{arr[i]=x;arr[i+1]=y;arr[i+2]=z};
function mesh(g,geo,m,order=0){
 const o=new T.Mesh(geo,m);o.renderOrder=order;o.frustumCulled=false;g.add(o);return o;
}
function fx(uniforms,vert,frag,options={}){
 return new T.ShaderMaterial(Object.assign({uniforms,transparent:true,depthWrite:false,toneMapped:false,
 side:T.DoubleSide,forceSinglePass:true,
 vertexShader:vert,
 fragmentShader:frag.replace(/}\s*$/,'')+'\n#include <colorspace_fragment>\n}'},options));
}
function uniforms(p){
 return {dark:{value:col(p.colors[0])},ink:{value:col(p.colors[1])},glow:{value:col(p.colors[2])},
 light:{value:col(p.colors[3])},clock:{value:0},alpha:{value:1}};
}
const palette='uniform vec3 dark,ink,glow,light;uniform float clock,alpha;\n';
function grid(rows,cols){
 const g=new T.BufferGeometry(),n=rows*cols,index=[];
 g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*3),3).setUsage(T.DynamicDrawUsage));
 const uv=new Float32Array(n*2);
 for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
    const k=j*cols+i;
    uv[2*k]=i/(cols-1);uv[2*k+1]=j/(rows-1);
    if(i&&j)index.push(k-cols-1,k-cols,k,k-cols-1,k,k-1);
 }
 g.setIndex(index);g.setAttribute('uv',new T.BufferAttribute(uv,2));return g;
}
// A parallel screen-up frame at regular distance intervals. The body never changes
// length when the head rounds a corner. Avoid Frenet normal flips at inflections.
function path(kind){
 const nodes=kind==='dragon'?
 [[0,.16,-1.7],[-1.42,.31,-3.15],[-2.91,.52,-5.32],[-3.12,2.01,-7.18],
 [-1.89,2.73,-7.89],[.54,2.48,-7.28],[2.68,1.81,-6.26],[3.14,.92,-5.19],
 [2.24,.51,-4.1],[.23,.74,-3.96],[-1.19,1.62,-4.68],[-1.59,2.37,-6.23],
 [-.85,2.7,-8.8],[1.82,2.33,-11.26],[3.25,1.56,-13.88],[2.24,.83,-16.5],[0,.26,-19.8]]:
 kind==='water'?[[0,.13,-1.48],[1.1,.55,-3.68],[1.55,.84,-5.21],[-.76,1.43,-8],[-1.9,.91,-10.94],[.2,.43,-14.25],[0,.17,-17]]:
 kind==='storm'?[[0,.12,-1.6],[-.87,1.23,-3.49],[-.15,2.32,-5.78],[1.3,2.2,-8],[0,.29,-12.3]]:
 [[0,.13,-1.53],[.72,.52,-3.51],[1.06,.98,-5.11],[-.91,1.74,-8.89],[-.76,1.13,-13.39],[0,.23,-18.33]];
 const curve=new T.CatmullRomCurve3(nodes.map(a=>new V(...a))),len=curve.getLength(),n=512;
 const pts=curve.getSpacedPoints(n),x=[],y=[],z=[];
 for(let i=0;i<=n;i++){
   z[i]=pts[min(i+1,n)].clone().sub(pts[max(0,i-1)]).normalize();
   x[i]=new V().crossVectors(up,z[i]).normalize();y[i]=new V().crossVectors(z[i],x[i]).normalize();
 }
 return {len,get(d,f){
   let t=sat(d/len)*n,k=min(n-1,Math.floor(t)),a=t-k;
   f.p.lerpVectors(pts[k],pts[k+1],a);
   f.x.lerpVectors(x[k],x[k+1],a);f.y.lerpVectors(y[k],y[k+1],a);f.z.lerpVectors(z[k],z[k+1],a);
   if(d>len||d<0)f.p.addScaledVector(f.z,d>len?d-len:d);
   return f;
 }};
}
function frame(){return {p:new V(),x:new V(),y:new V(),z:new V()}}
function pos(f,x,y,z=0){return f.p.clone().addScaledVector(f.x,x).addScaledVector(f.y,y).addScaledVector(f.z,z)}
function place(f,x,y,z,a,i){
 set3(a,i,f.p.x+f.x.x*x+f.y.x*y+f.z.x*z,f.p.y+f.y.y*y+f.z.y*z,f.p.z+f.x.z*x+f.y.z*y+f.z.z*z)
}
// Inked seals use four independent constructions. Drawing only once, all subsequent
// rotation uses the transformed plane. Readable in daylight through the colored border.
function sealTexture(kind,p) {
 const c=document.createElement('canvas');c.width=c.height=768;
 const q=c.getContext('2d');q.translate(384,384);q.scale(1.48,1.48);q.lineJoin='round';q.lineCap='round';
 const rgb=k=>'#'+p.colors[k].toString(16).padStart(6,'0');
 function line(w=2,k=3){
   q.strokeStyle=rgb(1);q.lineWidth=w+3.3;q.stroke();q.strokeStyle=rgb(k);q.lineWidth=w;q.stroke()
 }
 function ring(r,w=1.7,k=3,a=0,b=TAU,x=0,y=0){q.beginPath();q.arc(x,y,r,a,b);line(w,k)}
 function poly(a,w=2,k=3,fill=false){
   q.beginPath();a.forEach(([x,y])=>q.lineTo(x,y));q.closePath();
   if(fill){q.fillStyle=rgb(2);q.fill()}line(w,k);
 }
 function spin(n,fn){q.save();for(let j=0;j<n;j++){fn(j);q.rotate(TAU/n)}q.restore()}
 function star(n,s,r,w=1.8,k=3){poly(Array.from({length:n},(_,j)=>[r*sin(j*TAU*s/n),-r*cos(j*TAU*s/n)]),w,k)}
 const sides={fire:6,water:8,dragon:9,storm:5}[kind];
 ring(212,3);ring(201,1.2,2);ring(164,2.5);ring(154,1.7,2);ring(82,1);ring(68,2);
 spin(sides*9,j=>{
    const a=TAU/(9*sides);
    if(j%9>0)ring(182,1.8,j%3===0?2:3,a*.12,a*.84);
    if(j%3===0)poly([[-3,224],[0,231],[3,224],[0,219]],1,3,true);
    else{q.beginPath();q.moveTo(0,216);q.lineTo(0,220);line(1,2)}
 });
 spin(sides,j=>{
   poly([[-13,-208],[0,-252],[13,-208],[0,-190]],2,3);
   poly([[-5,-210],[0,-234],[5,-210],[0,-201]],1.4,3,true);
   ring(12,1.75,3,0,TAU,0,-180);
   for(let i=0;i<5;i++){
     q.save();q.rotate((i+1)*TAU/(6*sides));
     const d=(i+j)%3;
     q.beginPath();q.moveTo(-4,189);q.lineTo(-4,175);q.lineTo(5,189);q.lineTo(5,175);q.moveTo(-7,178+d*4);q.lineTo(7,178+d*4);line(.88,3);q.restore()
   }
 });
 if(kind==='fire'){star(3,1,158,3);q.rotate(PI/3);star(3,1,158,3);spin(3,()=>{ring(37,3,2,-.93,1.91,0,-37)})}
 if(kind==='storm'){star(5,2,155,3);q.rotate(PI/5);star(5,2,133,1.7,2);star(4,1,56,2,3)}
 if(kind==='water')spin(4,()=>{ring(69,3,3,-1.39,1.41,0,-88);ring(63,1.5,2,-1.3,1.18,0,-88);ring(18,3,3,0,TAU,0,-116)});
 if(kind==='dragon'){
   spin(3,()=>{star(3,1,154,2.4);q.rotate(TAU/9)});
   spin(9,()=>{poly([[0,58],[8,37],[1,21],[-7,42]],1.6,2,true)});
 }
 const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=2;return tex;
}
function seal(g,kind,p){
 const texture=sealTexture(kind,p);
 const plane=mesh(g,new T.PlaneGeometry(2,2),new T.MeshBasicMaterial({map:texture,depthWrite:false,transparent:true,side:T.DoubleSide,forceSinglePass:true,toneMapped:false}),8);
 const ripple=mesh(g,new T.PlaneGeometry(2,2),fx(uniforms(p),
  'varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  palette+`varying vec2 v;void main(){float r=length(v),d=abs(r-.623);
  float rad=exp(-d*19.)*.56+exp(-d*33.)*.34+exp(-r*1.8)*.22;
  gl_FragColor=vec4(mix(ink,glow,rad*.87),rad*alpha);`),7);
 plane.position.set(0,.17,-1.96);ripple.position.copy(plane.position);ripple.position.z-=.025;
 return function(t){
   const fade=kind==='dragon'?2.31:p.launch+.71;
   const v=1-step(fade-.49,fade,t),r=(kind==='dragon'?1.11-.26*step(.91,1.72,t):.87)*(.16+.84*step(0,.17,t))*(1+.042*sin(t*9.5)+.34*(1-v));
   plane.visible=ripple.visible=v>0;
   plane.scale.setScalar(r);ripple.scale.setScalar(r*1.32);
   plane.material.opacity=v*(kind==='dragon'?.94-.54*step(.69,1.61,t):.94);ripple.material.uniforms.alpha.value=v*.59;
   plane.rotation.z=(kind==='storm'?1:-1)*(t*1.12+.44*step(.15,.4,t))
 }
}

// One color mesh for the entire head. Each swept cross section defines a width
// and height. Flat paint bands along the sides preserve a two-tone silhouette.
function dragonHead(g) {
 const positions=[],colors=[],indices=[],cache=new Map();
 const ink=0x102b63,mid=0x096dac,deep=0x12438b,jade=0x0ed9dc,sea=0x05aacb,
 pale=0x8cfaff,white=0xf3ffff,gold=0xffd882,ochre=0xb66e42,lip=0x661e52;
 const skin=[ink,deep,mid,sea,jade],scale=[deep,mid,jade,pale,white],ice=[mid,sea,pale,white,white],
 brass=[0x804331,ochre,0xf0aa49,gold,0xfff6ca];
 const flat=c=>[c,c,c,c,c];
 function tube(points,pal,n=10){
   let lastX;
   for(let j=0;j<points.length;j++){
     let [x,y,z,w,h=w]=points[j],axis=new V(...points[min(j+1,points.length-1)]).sub(new V(...points[max(0,j-1)])).normalize();
     let X=lastX ? lastX.clone().addScaledVector(axis,-axis.dot(lastX)) : new V().crossVectors(Math.abs(axis.y)>.91?right:up,axis);
     X.normalize();lastX=X;
     let Y=new V().crossVectors(axis,X);
     const base=positions.length/3;
     for(let i=0;i<n;i++){
       let a=TAU*i/n,r=cos(a),s=sin(a);
       const u=X.clone().multiplyScalar(r).addScaledVector(Y,s);
       positions.push(x+X.x*w*r+Y.x*h*s,y+X.y*w*r+Y.y*h*s,z+X.z*w*r+Y.z*h*s);
       const c=pal[u.y<-.56?0:u.y<-.15?1:u.y<.2?2:u.y<.71?3:4];
       if(!cache.has(c))cache.set(c,col(c));
       cache.get(c).toArray(colors,colors.length);
       const a0=base+i,b0=base+(i+1)%n;
       if(j)indices.push(a0-n,b0-n,b0,a0-n,b0,a0)
     }
     if(j===0||j===points.length-1)for(let i=1;i<n-1;i++)indices.push(base,base+i,base+i+1)
   }
 }
 function oval(x,y,z,r,h,l,pal,tilt=0,n=10){
   const points=[];
   for(let j=0;j<=7;j++){
     const t=PI*j/7,delta=-cos(t)*l;
     points.push([x,y+delta*tilt,z+delta,r*sin(t),h*sin(t)])
   }
   tube(points,pal,n)
 }
 // Skull, bridge, snout, lips and an open lower jaw
 tube([[0,0,-.8,.24,.27],[0,.03,-.54,.47,.49],[0,.04,-.16,.57,.553],
 [0,.018,.22,.526,.412],[0,.03,.56,.378,.253],[0,.03,.81,.311,.183],
 [0,.083,1.098,.33,.18],[0,.13,1.28,.246,.125],[0,.13,1.35,.12,.056]],skin,14);
 tube([[0,-.172,.14,.416,.218],[0,-.18,.45,.369,.149],[0,-.136,.76,.319,.062],[0,-.081,1.12,.326,.062],[0,-.039,1.295,.196,.047]],ice,12);
 tube([[0,-.23,.27,.342,.146],[0,-.23,.58,.31,.133],[0,-.172,1.07,.276,.047],[0,-.136,1.235,.161,.019]],flat(0x441c4c),10);
 tube([[0,-.252,.15,.365,.152],[0,-.399,.58,.33,.126],[0,-.47,.9,.255,.097],[0,-.438,1.113,.17,.08],[0,-.424,1.19,.069,.032]],ice,12);
 tube([[0,-.237,.25,.334,.147],[0,-.321,.584,.312,.061],[0,-.388,.927,.237,.033],[0,-.39,1.134,.111,.02]],flat(lip),10);
 oval(0,-.333,.82,.131,.051,.29,flat(0xff6981),-.132);
 tube([[0,-.498,.67,.115],[0,-.655,.535,.089],[0,-.742,.262,.07],[0,-.819,-.18,.001]],ice,7);
 // The crown ridge is visible when the dragon dives away.
 tube([[0,.23,1.14,.032],[0,.274,.74,.067,.029],[0,.477,.28,.101,.038],[0,.598,-.033,.145,.053],[0,.638,-.388,.13,.094],[0,.8,-.9,.005]],scale,7);
 tube([[0,.392,.44,.009],[0,.488,.26,.078,.032],[0,.527,.077,.014]],brass,6);
 for(const s of [-1,1]){
   const S=(points,pal,n)=>tube(points.map(u=>[s*u[0],...u.slice(1)]),pal,n);
   // Sea-green layered vanes, flaring outward like breaking waves.
   for(let i=0;i<9;i++){
     const a=.1+i*.318;
     const x=.535*sin(a),y=.48*cos(a),r=.84+.119*cos(i*2.32);
     const sx=sin(a)*r,sy=cos(a)*r;
     S([[x*.73,y*.65,.067-.11*(i%2),.128],[x,y,-.33,.21],
        [sx*.86,sy*.86,-.64,.183],[sx,sy,-1.06,.098],[sx*1.29,sy*1.15+.075,-1.42-.371*sin(i*13.96),.002]],i%2?scale:skin,7);
     S([[x*.83,y*.79,.12,.028],[x*1.13,y*1.16,-.28,.085],[sx*1.087,sy*1.105,-.601,.086],
        [sx*1.26,sy*1.15,-.92,.042],[sx*1.376,sy*1.125+.142,-1.18-.266*sin(i*9.1),.001]],i%2?ice:scale,6)
   }
   // A leaf ear and hooked stag horns with a second tine.
   S([[.365,.213,-.26,.141],[.637,.431,-.436,.168],[.86,.533,-.557,.094],[1.068,.612,-.668,.004]],scale,7);
   S([[.34,.373,-.184,.114],[.387,.683,-.339,.106],[.465,.767,-.66,.081],[.616,.869,-.983,.068],[.673,1.136,-1.375,.037],[.798,1.315,-1.588,.001]],brass,9);
   S([[.39,.685,-.504,.086],[.397,.896,-.557,.06],[.483,1.139,-.521,.04],[.51,1.349,-.613,.001]],brass,9);
   S([[.608,.855,-.963,.067],[.831,.939,-1.098,.039],[.974,1.036,-1.338,.001]],brass,7);
   S([[.33,.413,-.213,.13],[.361,.49,-.244,.121]],scale);
   // Enlarged almond eyes, dark upper liner, iris, pupils and catchlights.
   oval(.46*s,.131,.25,.095,.127,.246,flat(ink),-.322);
   oval(.472*s,.13,.274,.095,.079,.207,flat(0xffab3c),-.313);
   oval(.501*s,.132,.293,.074,.079,.094,flat(0xffec64),-.335);
   oval(.568*s,.134,.31,.016,.064,.023,flat(0x282339),-.3,6);
   oval(.582*s,.172,.317,.011,.018,.024,flat(white),0,6);
   S([[.335,.095,.595,.025],[.422,.215,.378,.074],[.521,.309,.137,.089],[.621,.376,-.034,.084],[.79,.473,-.234,.001]],ice,7);
   S([[.417,.042,.465,.015],[.532,.023,.167,.052],[.643,.031,.004,.067],[.86,.151,-.116,.004]],scale,8);
   S([[.291,-.094,.736,.035],[.401,-.174,.489,.089],[.501,-.166,.219,.114],[.622,-.183,-.132,.102],[.908,-.108,-.417,.004]],ice,7);
   S([[.325,.075,.848,.014],[.361,.129,1.043,.046],[.305,.221,1.203,.037],[.224,.241,1.293,.012]],scale,7);
   oval(s*.209,.253,1.148,.056,.038,.085,flat(ink),-.279);
   for(let j=0;j<4;j++){
     let z=1.067-j*.157,x=.26+.017*j,y=-.124-j*.023;
     S([[x,y,z,.041],[x-.009,y-(j===0?.137:.057),z-.011,.027],[x-.03,y-(j===0?.215:.105),z-.059,.002]],flat(white),7)
   }
   S([[.183,-.397,.976,.036],[.177,-.26,1.007,.001]],flat(white),7);
   // Paired moustaches curl back to either side of the head.
   S([[.224,-.019,1.056,.044],[.494,-.038,1.213,.039],[.681,-.144,1.201,.037],[.817,-.236,1.085,.03],
      [.965,-.265,.829,.026],[1.086,-.227,.529,.024],[1.157,-.099,.202,.021],[1.285,.058,-.031,.018],
      [1.411,.128,-.347,.016],[1.509,.105,-.613,.012],[1.573,.012,-.79,.004]],brass,8);
   S([[.313,-.112,.777,.037],[.604,-.244,.442,.033],[.762,-.39,.083,.031],[.982,-.466,-.23,.018],[1.177,-.463,-.534,.002]],ice,6);
 }
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
 geo.setIndex(indices);
 const tick={value:0};
 const head=mesh(g,geo,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,toneMapped:false}));
 head.userData.tick=tick;
 // Outer whiskers trail the turn and the tips of the mane flex in the current.
 head.material.onBeforeCompile=shader=>{
   shader.uniforms.flightPhase=tick;
   shader.vertexShader='uniform float flightPhase;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
     #include <begin_vertex>
     float filament=smoothstep(1.06,1.56,abs(position.x));
     float tuft=smoothstep(.71,1.5,-position.z)*(1.-smoothstep(.63,.94,position.y));
     transformed.y+=.102*filament*sin(5.2*flightPhase+position.z*2.8+position.x);
     transformed.x+=.074*tuft*sin(6.3*flightPhase+position.z*3.4+position.y*5.1);
   `);
 };
 return head;
}
function dragon(g,p,path){
 const head=dragonHead(g),basis=new T.Matrix4(),frame0=frame(),f=frame(),m=uniforms(p);
 const rows=88,cols=17,skinGeo=grid(rows,cols),finGeo=grid(rows,5);
 const surface=mesh(g,skinGeo,fx(m,`varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   palette+`varying vec2 v;
   void main(){
     float a=6.283185*v.x,top=cos(a),side=sin(a),u=v.y;
     float scale=1.-smoothstep(.67,1.,u)*.47;
     vec2 cell=vec2(v.x*14.,u*26.);
     cell.x+=step(.5,fract(cell.y*.5))*.5;
     float x=fract(cell.x)-.5,sc=fract(cell.y)+1.48*x*x;
     float edge=smoothstep(.835,.93,sc)-smoothstep(.95,1.01,sc);
     float shine=step(.735,sc)*(1.-step(.882,sc));
     float tint=.56*top+.31*side+.08*sin(18.*u-clock*4.);
     vec3 c=mix(dark,ink,smoothstep(-.1,.24,tint));
     c=mix(c,glow,smoothstep(.49,.59,tint)*.76);
     c=mix(c,dark,edge*.67);c=mix(c,light,shine*.38);
     c=mix(c,light,step(.93,top)*.67);
     c=mix(c,glow,step(.95,abs(side))*.64);
     float belly=step(top,-.46);
     vec3 cream=mix(vec3(.29,.57,.68),vec3(.81,1.,1.),step(.18,fract(27.*u+.26*top)));
     c=mix(c,cream,belly);
     c=mix(c,vec3(1.,.81,.363),step(abs(top+.45),.06));
     gl_FragColor=vec4(c*scale,1.);`,{transparent:false,depthWrite:true}));
 const fin=mesh(g,finGeo,fx(m,`varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    palette+`varying vec2 v;void main(){vec3 c=mix(ink,glow,step(.25,v.x));c=mix(c,light,step(.78,v.x));
    gl_FragColor=vec4(c,1.);`,{transparent:false,depthWrite:true}));
 const A=skinGeo.attributes.position,B=finGeo.attributes.position;
 const circle=Array.from({length:cols},(_,i)=>[sin(i*TAU/(cols-1)),cos(i*TAU/(cols-1))]);
 return function(d,t,tail,scale){
   m.clock.value=t;
   path.get(d,frame0);
   head.position.copy(frame0.p);basis.makeBasis(frame0.x,frame0.y,frame0.z);head.userData.tick.value=t;
   head.setRotationFromMatrix(basis);head.rotateZ(.16*sin(t*4.1));head.scale.setScalar(scale*1.08);
   head.visible=scale>.005;
   fin.visible=surface.visible=d>tail+.01;
   if(!surface.visible)return;
   const length=min(p.span,d-tail);
   for(let j=0;j<rows;j++){
     let t0=j/(rows-1),off=length*t0,along=d-off,k=off/p.span;
     path.get(along,f);
     const r=p.width*(1-.135*k-.864*Math.pow(k,3))*step(0,.41,along)*step(tail-.01,tail+.53,along)*
       (1+.051*sin(k*22-t*5))*step(path.len+.165,path.len-.18,along);
     const a=sin(k*15+t*3.7)*.14;
     for(let i=0;i<cols;i++){
       let u=circle[i][0],v=circle[i][1];
       place(f,r*(u*cos(a)+v*sin(a)),r*(v*cos(a)-u*sin(a)),0,A.array,(j*cols+i)*3)
     }
     for(let i=0;i<5;i++){
       const s=i/4,crest=.82+.5*sin(2.14*j+1.24)+.22*sin(4.31*j),height=r*(.89+s*crest*(p.saddle?step(.06,.14,Math.abs(k-.21)):1));
       place(f,height*sin(a),height*cos(a),-r*s*1.46,B.array,(j*5+i)*3)
     }
   }
   A.needsUpdate=B.needsUpdate=true;
 }
}

// Longitudinal impact streams have their own curvature and cross sections. The same
// topology is used for water and fire, with distinct thresholds and taper.
function comet(g,kind,p,path){
 const water=kind==='water',storm=kind==='storm',m=uniforms(p),rows=33,cols=17;
 const geo=grid(rows,cols),attr=geo.attributes.position,f=frame();
 const tube=mesh(g,geo,fx(m,
  `varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   palette+`varying vec2 v;
    void main(){
      float a=v.x*6.283185,k=v.y,t=clock*9.;
      float flick=sin(5.*a+8.*k-t)+.49*sin(8.*a-18.*k+t*.63)+.3*cos(17.*a+k*14.+t);
      float edge=fract(v.x*3.+k*2.+.099*flick-t*.19);
      float heat=1.0-smoothstep(.15,1.,k)+.19*flick;
      vec3 c=mix(dark,ink,smoothstep(.16,.25,heat));c=mix(c,glow,step(.65,heat));c=mix(c,light,step(.96,heat));
      c=mix(c,light,step(.944,edge)*.87);
      `+(water?`c=mix(c,dark,.31*step(.09,edge));c=mix(c,light,.53*step(.67,cos(a*3.+k*17.+flick*.45))); `:'')+`
      float fade=1.-smoothstep(.53,1.,k+.12*flick);
      gl_FragColor=vec4(c,fade*alpha);`),11);
 const ball=mesh(g,new T.SphereGeometry(1,28,18),fx(m,`
    varying vec3 v,n;uniform float clock;
    void main(){
     v=position;
     float d=.043*sin(position.x*6.+clock*12.)*sin(8.*position.z+clock*9.);
     vec4 p=modelViewMatrix*vec4(position*(1.+d),1.);
     n=normalMatrix*normal;gl_Position=projectionMatrix*p;
    }`,palette+`
    varying vec3 v,n;
    void main(){
      float rim=abs(normalize(n).z);
      float w=sin(11.*v.y+3.*v.z+clock*9.+1.54*cos(v.x*6.+clock*6.31))*.52+.53;
      vec3 c=mix(dark,ink,step(.09,rim));
      c=mix(c,glow,step(.4,rim+.21*w));
      c=mix(c,light,step(.89,rim+.17*w));
      c=mix(c,light,step(.988,w));
      c=mix(c,light,1.-smoothstep(.05,.26,rim));
      gl_FragColor=vec4(c,alpha);`,{side:T.FrontSide}),12);
 return function(d,t,fade,scale){
   m.clock.value=t;m.alpha.value=scale*(water?.84:1);
   path.get(d,f);
   ball.position.copy(f.p);ball.scale.setScalar(p.width*scale*(.84+.03*sin(25.*t)));
   ball.visible=scale>.01;ball.rotation.set(t*2.8,t*3.41,-t*4.4);
   tube.visible=d>.02&&scale>.001;
   if(!tube.visible)return;
   const length=min(d,p.span);
   for(let j=0;j<rows;j++){
     const k=j/(rows-1),off=k*length,along=d-off;
      path.get(along,f);
      let r=scale*p.width*(1-.76*k)*step(0,.48,along)*(.77+.23*sin(19*k-12*t));
      if(storm)r*=.41;
      for(let i=0;i<cols;i++){
        let a=i*TAU/(cols-1)-7*t+off*1.43;
        const radius=r*(.95+.22*cos(3*a+.63*off-t*9)+.13*sin(6*a-off*3+t*7));
        place(f,radius*cos(a),radius*sin(a),0,attr.array,(j*cols+i)*3)
      }
   }
   attr.needsUpdate=true
 };
}
// Multiple independent swept blades, sharing one draw call.
function strips(rows,n) {
 const geo=grid(rows*n,2),index=[],uv=geo.attributes.uv.array;
 for(let s=0;s<n;s++)for(let j=0;j<rows;j++){
    const i=(s*rows+j)*2;
    uv[2*i+1]=uv[2*i+3]=j/(rows-1);
    if(j)index.push(i-2,i-1,i,i-1,i+1,i);
 }
 geo.setIndex(index);return geo;
}
function wake(g,kind,p,path) {
 const isD=kind==='dragon',water=kind==='water',storm=kind==='storm',n=isD?4:water?5:5,rows=50,m=uniforms(p);
 const geo=strips(rows,n),A=geo.attributes.position,f=frame();
 const material=fx(m,
 `varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 palette+`varying vec2 v;void main(){
   float b=v.x;
   float coat=.032*cos(v.y*37.-clock*8.);
   vec3 c=mix(ink,glow,step(.312+coat,b));
   c=mix(c,light,step(.76+coat,b));c=mix(c,light,1.-step(.078,b));
   float a=alpha*min(1.,min(v.y*14.,(1.-v.y)*7.))*(.6+.4*b);
   gl_FragColor=vec4(c,a);
 }`);
 const tail=mesh(g,geo,material,15);
 return function(d,t,cut,scale) {
   const span=min(d-cut,p.span);
   tail.visible=span>.02&&scale>.01;if(!tail.visible)return;
   m.clock.value=t;m.alpha.value=scale*(isD?.71:1);
   for(let j=0;j<rows;j++){
     const k=j/(rows-1),along=d-k*span,profile=sin(k*PI);
     path.get(along,f);
     for(let i=0;i<n;i++){
       const thick=i<(water?3:2);
       let a=i*TAU/n+t*(isD?1.46:water?4.48:7.12)+k*(isD?-8.9:water?8.1:9.5)+sin(k*12.+i*19.8+t*5.1)*.151;
       let r=water?(.68+.21*sin(k*11.+i+4.*t))*(.5+profile):
             isD?(.48+.315*profile+.1*cos(17.*k+TAU*i/n)):(.43+.53*profile+.21*sin(2.12*i+11.*k));
       let w=thick?(water?.348:isD?.114:.21):.052;
       if(storm){r*=.78;r+=.13*sin(348.97*j+7.1*Math.floor(t*28)+i);w*=.665}
       if(!isD)r*=max(.25,step(0,.715,along));
       const rr=r*scale*(.235+.765*step(0,.14,k))*(1-.76*step(.75,1,k));
       let width=profile*w*scale;
       const h=(i*rows+j)*6;
       place(f,cos(a)*rr,sin(a)*rr,0,A.array,h);
       place(f,cos(a+.24*width)*(rr+width),sin(a+.24*width)*(rr+width),0,A.array,h+3)
     }
   }
   A.needsUpdate=true
 }
}
// Around the fireball each tongue starts under its surface and tapers back against
// the direction of motion. The cutting wave instead has two broad blade-shaped fins.
function fronts(g,p,kind) {
 const water=kind==='water',m=uniforms(p),n=water?4:13,rows=water?36:18;
 const geo=strips(rows,n),pos=geo.attributes.position;
 const sheet=mesh(g,geo,fx(m,
  `varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  palette+`varying vec2 v;void main(){
   float y=v.y;
   float f=sin(31.*y-9.*clock)+sin(17.*y-19.*clock)*.5;
   `+(water?`
     float foam=v.x+.039*f;
     vec3 c=mix(ink,glow,step(.25,foam));c=mix(c,light,step(.82,foam));
     c=mix(c,light,1.-smoothstep(.03,.064,abs(foam-.61)));
     float a=.74+v.x*.25;
   `:`
     float fz=v.x+.52*y+.07*f;
     vec3 c=mix(light,glow,step(.32,fz));c=mix(c,ink,step(.698,fz));
     c=mix(c,dark,.61*step(1.15,fz)); float a=1.-.79*smoothstep(.82,1.,y);
   `)+`
   gl_FragColor=vec4(c,a*alpha);
  }`),14);
 return function(t,d,f,scale){
   const size=scale*step(0,.24,t);
   sheet.visible=size>.004;if(!sheet.visible)return;
   const travel=step(0,1.8,d);
   m.alpha.value=size;m.clock.value=t;
   for(let i=0;i<n;i++){
     const angle=i*TAU/n+t*(water?4.94:-2.1);
     for(let j=0;j<rows;j++){
       const u=j/(rows-1),index=(i*rows+j)*6;
       if(!water) {
         const arc=angle+u*(.36+.19*sin(t*13.7+u*11.2+i*2.93));
         const amp=.48+.39*sin(1.72*i+t*8.4)+.21*cos(4.81*i-t*3.);
         const r=.31+(.46+.21*amp)*sin(u*2.39)+u*.25*amp;
         const half=(.32+.061*sin(14.1*u-t*17.23+i))*Math.pow(1-u,.7);
         const back=.21-u*(.29+travel*.92+amp*(.16+.53*travel));
         const rise=u*u*(1.-.61*travel)*(.51+.34*amp);
         place(f,size*cos(arc-half)*r,size*(sin(arc-half)*r+rise),back*size,pos.array,index);
         place(f,size*cos(arc+half)*r,size*(sin(arc+half)*r+rise),back*size,pos.array,index+3)
       }else{
         const fine=i%2;
         const r=size*(.71+travel*.81)*(fine?.91:1);
         const arc=angle+(u-.5)*2.64,z=size*(.52-1.57*u*u);
         const inner=r*(1+sin(PI*u)*.13),outer=inner+r*Math.pow(sin(PI*u),.76)*(fine?.083:.34);
         place(f,cos(arc)*inner,sin(arc)*inner,z,pos.array,index);
         place(f,cos(arc)*outer,sin(arc)*outer,z-.145*sin(PI*u),pos.array,index+3)
       }
     }
   }
   pos.needsUpdate=true;
 }
}
function flare(g,p) {
 const m=uniforms(p);
 const plane=mesh(g,new T.PlaneGeometry(2,2),fx(m,`
   uniform float radius;varying vec2 v;
   void main(){v=position.xy;vec4 q=modelViewMatrix*vec4(0.,0.,0.,1.);q.xyz*=1.-clamp(.61*radius/max(.02,-q.z),0.,.26);q.xy+=radius*v;gl_Position=projectionMatrix*q;}`,palette+`
   varying vec2 v;
   void main(){
    float r=length(v);float a=1.-smoothstep(.04,1.,r);
    float line=pow(abs(v.x)*.65+abs(v.y)*4.15,.435);
    vec3 c=mix(ink,light,exp(-r*5.));
    gl_FragColor=vec4(c,alpha*a*a*(.53+.74*exp(-line*3.)));
   }`,{blending:T.AdditiveBlending}),21);
 m.radius={value:1};
 return function(center,r,opacity){plane.visible=opacity>.005;m.radius.value=r;m.alpha.value=opacity;plane.position.copy(center)}
}
// Ballistic fragments and spray. A fixed pool of camera-facing quads avoids
// individual transparent-object sort costs and tiny mobile point-size limits.
function particles(g,p,kind){
 const cap=kind==='dragon'?264:184,m=uniforms(p);
 const geo=new T.BufferGeometry(),P=new Float32Array(cap*12),Q=new Float32Array(cap*16);
 const a=new T.BufferAttribute(P,3).setUsage(T.DynamicDrawUsage),b=new T.BufferAttribute(Q,4).setUsage(T.DynamicDrawUsage);
 const index=[],uv=[];
 for(let i=0;i<cap;i++){
   let k=i*4;
   index.push(k,k+1,k+2,k,k+2,k+3);uv.push(-1,-1,1,-1,1,1,-1,1)
 }
 geo.setAttribute('position',a);geo.setAttribute('phase',b);geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setIndex(index);
 const o=mesh(g,geo,fx(m,
  `attribute vec4 phase;varying vec2 v;varying vec2 choice;void main(){
      v=uv;choice=phase.zw;vec4 q=modelViewMatrix*vec4(position,1.);
      float a=phase.y,c=cos(a),s=sin(a);
      q.xy+=mat2(c,s,-s,c)*uv*phase.x;
      gl_Position=projectionMatrix*q;
  }`,palette+`varying vec2 v,choice;
   void main(){
     float r=length(v);
     float q=choice.x;
     float x=abs(v.x),y=abs(v.y);
     float shape=q<.42?sqrt(x)+sqrt(y):q<.7?length(vec2(x*(1.53-.5*v.y),y)):2.94*x+y;
     float a=1.-smoothstep(.86,1.,shape);
     vec3 c=mix(light,glow,smoothstep(.48,.81,shape));
     if(q>.79)c=mix(c,ink,.28);
     gl_FragColor=vec4(c,choice.y*(a+.16*(1.-smoothstep(.0,1.,r))));
   }`),20);
 const data=Array.from({length:cap},()=>({p:new V(),v:new V(),ttl:0,size:0,base:0,kind:0,spin:0}));
 const drops=kind==='water'||kind==='dragon';
 let which=0,seed=13,carry=0,impact=false;
 const rnd=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296};
 function spawn(c,burst,boost=1){
   const q=data[which++%cap];
   let az=rnd()*TAU,lat=rnd()*2-1,rad=Math.sqrt(1-lat*lat),r=(burst?.21:.44)*rnd();
   q.v.set(cos(az)*rad,lat,sin(az)*rad);
   q.p.copy(c).addScaledVector(q.v,r);
   q.v.multiplyScalar((burst?3.2+rnd()*6.5:1.86+rnd()*1.28)*boost);
   q.v.z+=burst?.42:1.163;
   q.v.y+=(drops?1.4:.87)*boost;
   q.ttl=q.base=(burst?.34:.29)+rnd()*(drops?.63:.52);
   q.size=(.036+rnd()*.089)*(burst?1.56:1);
   q.spin=3.46*(rnd()-.5);
   q.kind=rnd()
 }
 return {reset(){for(const q of data)q.ttl=0;impact=false;carry=0;which=0;seed=67},
 tick(dt,t,f,active){
   if(active){
     const rate=t<p.launch?49:kind==='dragon'?143:108;
     carry+=rate*dt;
     while(carry>=1){spawn(f.p,false,t<p.launch?.55:1);carry--}
   }
   if(t>=p.hit&&!impact){impact=true;for(let i=0;i<123;i++)spawn(f.p,true,1.18)}
   let n=0;
   for(const q of data){
      if(q.ttl<=0)continue;
      q.ttl-=dt;if(q.ttl<=0)continue;
      q.v.y+=(drops?-7.93:kind==='fire'?2.3:-2.2)*dt;
      q.p.addScaledVector(q.v,dt);
      let u=q.ttl/q.base,r=q.size*Math.sqrt(u),rot=q.kind>.69?-Math.atan2(q.v.x,q.v.y):q.spin*t;
      for(let j=0;j<4;j++){
        const k=n*4+j;
        set3(P,3*k,q.p.x,q.p.y,q.p.z);
        Q[k*4]=r;Q[k*4+1]=rot;Q[k*4+2]=q.kind;Q[k*4+3]=sat(u*2.31)
      }
      n++
   }
   o.visible=n>0;geo.setDrawRange(0,n*6);a.needsUpdate=b.needsUpdate=true
 }};
}

function blast(g,p,kind,path){
 const geo=grid(15,41),pos=geo.attributes.position,m=uniforms(p),water=kind==='water'||kind==='dragon';
 const crown=mesh(g,geo,fx(m,
   `varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   palette+`varying vec2 v;void main(){
     float band=sin(47.*v.x+v.y*7.)*.065+v.y;
     vec3 c=mix(dark,ink,step(.11,band));
     c=mix(c,glow,step(.48,band));c=mix(c,light,step(.82,band));c=mix(c,light,step(.83,fract(band*5.))*.47);
     gl_FragColor=vec4(c,alpha*(.43+.52*v.y));
   }`),17);
 const ringMat=fx(m,`varying vec2 v;void main(){v=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  palette+`varying vec2 v;void main(){
   float r=length(v);
   float i=1.-smoothstep(.005,.052,abs(r-.924));
   float q=1.-smoothstep(.004,.021,abs(r-.751));
   gl_FragColor=vec4(mix(glow,light,i),alpha*min(1.,i+q+.37*exp(-abs(.78-r)*10.)));
  }`);
 const ring=mesh(g,new T.PlaneGeometry(2,2),ringMat,18),
 shock=mesh(g,new T.PlaneGeometry(2,2),ringMat,19);
 const center=path.get(path.len,frame()).p;
 crown.position.copy(center);ring.position.copy(center);shock.position.copy(center);
 ring.rotation.x=-1.416;shock.rotation.x=.31;
 return function(t){
   const k=sat((t-p.hit)/(p.time-p.hit));
   shock.visible=ring.visible=crown.visible=k>0&&k<1;
   if(!crown.visible)return;
   const radius=Math.sqrt(k)*(kind==='dragon'?6.38:4.95),a=1-step(.17,.98,k);
   m.alpha.value=a;
   ring.scale.setScalar(radius*1.4);shock.scale.setScalar(radius*.96);
   for(let i=0;i<=40;i++){
     let u=i*TAU/40,spike=sin(u*13.)*.42+cos(u*17.)*.38;
     for(let j=0;j<15;j++){
       let v=j/14.,w=u-v*(water?.32:.64);
       let r=radius*(.31+v*.357+v*v*(.16+spike*.318))*(1+.06*sin(u*4.));
       if(water)r+=1.26*v*v*v*sin(3.7*k);
       let y=-.33+v*(1.87+spike*2.26)*sin(PI*Math.sqrt(k));
       if(kind==='fire'){y-=v*v*.85*sin(u*21.+k*17.51);r*=.92+.11*sin(u*7.-k*9.)}
       set3(pos.array,(j*41+i)*3,r*cos(w),y,r*sin(w))
     }
   }
   pos.needsUpdate=true
 }
}
function thunder(g,p,path){
 const m=uniforms(p),rows=23,n=14,geo=strips(rows,n),attr=geo.attributes.position;
 const bolts=mesh(g,geo,fx(m,`varying vec2 v;
   void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   palette+`varying vec2 v;void main(){
     float r=abs(v.x-.5)*2.;
     vec3 c=mix(light,glow,step(.28,r));c=mix(c,ink,step(.49,r));
     gl_FragColor=vec4(c,alpha*(1.-.77*smoothstep(.42,.99,r)));
   }`),16);
 const crown=mesh(g,new T.PlaneGeometry(2,2),new T.MeshBasicMaterial({map:sealTexture('storm',p),transparent:true,depthWrite:false,side:T.DoubleSide,forceSinglePass:true,toneMapped:false}),13);
 const point=path.get(path.len,frame()).p;
 bolts.position.copy(point);crown.position.copy(point);crown.position.y+=4.62;
 crown.rotation.x=1.16;
 let last=-1;
 return function(t){
   crown.visible=t>.57&&t<2.28;
   if(crown.visible){
      crown.rotation.z=-3.17*t;crown.scale.setScalar(3.37*step(.57,1.39,t));
      crown.material.opacity=step(2.28,2.02,t)
   }
   bolts.visible=t>1.21&&t<2.48;
   if(!bolts.visible)return;
   m.alpha.value=step(1.21,1.5,t)*step(2.48,2.08,t)*(.86+.14*cos(t*56));
   const f=Math.floor(t*21);
   if(last===f)return;
   last=f;
   const hash=i=>sin(i*384.19+f*21.884)*.71+cos(i*511.73-f*6.54)*.29;
   for(let i=0;i<n;i++){
      const major=i<3,angle=i*2.39996+t*1.14;
      let z0=major?0:hash(i)*.4,rad=major?1.8:.69;
      const h=major?8.61:1.37+Math.abs(hash(i))*4.,thick=i===0?.32:major?.153:.08;
      for(let j=0;j<rows;j++){
         let y=j/(rows-1),u=i===0?.22:rad*y;
         let jitter=hash(i*41+j)*(major?.62:.32);
         const x=cos(angle)*u+(sin(y*11.+i*3.71)*.38+jitter)*sin(PI*y)+(major?0:cos(angle)*3.51*y);
         const z=sin(angle)*u+z0+hash(i+j*7)*.28;
         const w=thick*(.87+.21*cos(j*5.33));
         const idx=(i*rows+j)*6;
         set3(attr.array,idx,x-w,h*y,z);set3(attr.array,idx+3,x+w,h*y,z)
      }
   }
   attr.needsUpdate=true
 }
}
function spell(kind){
 const p=cfg[kind],g=new T.Group();g.name='術 · '+kind;
 const path0=path(kind),isD=kind==='dragon',f=frame(),sealTick=seal(g,kind,p);
 const projectile=isD?dragon(g,p,path0):comet(g,kind,p,path0);
 const wakeTick=wake(g,kind,p,path0),light=flare(g,p),hit=blast(g,p,kind,path0),sparks=particles(g,p,kind);
 const lightning=kind==='storm'?thunder(g,p,path0):null;
 const wave=!isD&&!lightning?fronts(g,p,kind):null;
 let t=0;
 function tick(dt){
   t+=dt;
   if(t>=p.time)return false;
   let q=sat((t-p.launch)/(p.hit-p.launch));
   let d=path0.len*(isD?q*(.915+.085*q):q*(.66+.34*q));
   let head=step(0,.22,t)*step(p.hit+.163,p.hit-.016,t);
   const cut=isD?(path0.len*step(p.hit-.98,p.hit+.39,t)):0;
   path0.get(d,f);
   sealTick(t);
   if(isD)projectile(d,t,cut,head*step(-.15,1.04,d));
   else projectile(d,t,0,head);
   const puff=step(p.hit-.065,p.hit+.05,t)*step(p.time,p.hit+.155,t);
   wakeTick(d,t,cut,isD?step(p.hit+.285,p.hit,t):head);
   hit(t);if(lightning)lightning(t);if(wave)wave(t,d,f,head);
   sparks.tick(dt,t,f,t<p.hit);
   light(f.p,puff*3.84+head*(isD?2.1:1.67),puff*.46+head*(isD?.24:.385));
   return true
 }
 return {kind,tick,g,start(origin,dir){
   const z=dir.clone().negate().normalize();
   if(z.lengthSq()<.5)z.set(0,0,1);
   const x=new V().crossVectors(Math.abs(z.y)>.999?new V(0,0,1):up,z).normalize();
   const y=new V().crossVectors(z,x);
   g.setRotationFromMatrix(new T.Matrix4().makeBasis(x,y,z));g.position.copy(origin);
   sparks.reset();t=0;tick(.01);
 },dispose(){
   g.removeFromParent();
   const unique=new Set();
   g.traverse(o=>{if(!o.isMesh)return;unique.add(o.geometry);unique.add(o.material);if(o.material.map)unique.add(o.material.map)});
   unique.forEach(item=>item.dispose());
 }};
}
// Sample a moving spine by arc length. Its first section follows the head,
// successive sections follow their predecessor at a fixed distance.
function livingDragon(scene,ridden){
 const g=new T.Group(),p={...cfg.dragon,saddle:ridden,span:ridden?15:12.4,width:ridden?.60:.465};
 const n=64,h=p.span/n,chain=Array.from({length:n+1},()=>new V()),axis=new V(),side=new V(),rear=new V();
 let first=true,clock=0;
 const path={len:100,get(d,f){
   const i=Math.min(n-.0001,Math.max(0,(24-d)/h)),j=Math.floor(i);
   f.p.lerpVectors(chain[j],chain[j+1],i-j);
   f.z.subVectors(chain[Math.max(0,j-1)],chain[Math.min(n,j+2)]).normalize();
   if(j===0)f.z.copy(axis);
   f.x.crossVectors(up,f.z).normalize();f.y.crossVectors(f.z,f.x).normalize();
   const ripple=Math.max(0,i/n-.23);
   f.p.addScaledVector(f.x,Math.sin(clock*4-i*.124)*ripple*1.45);
   f.p.y+=Math.cos(clock*3.35-i*.159)*ripple*.73;
   return f
 }};
 const skin=dragon(g,p,path),trail=wake(g,'dragon',p,path);scene.add(g);
 return {draw(point,d,t){
   clock=t;axis.copy(d).normalize();side.crossVectors(up,axis).normalize();
   if(ridden){axis.y*=.17;axis.normalize()}
   const reset=first||point.distanceToSquared(chain[0])>110;
   chain[0].copy(point);
   if(ridden){
     chain[0].addScaledVector(axis,2.9).addScaledVector(side,.42*sin(2.3*t));
     chain[0].y+=.47+.1*sin(3.8*t)
   }
   const fixed=ridden?13:3;
   for(let i=1;i<=n;i++){
     let v=chain[i];
     if(i<=fixed){
       v.copy(chain[0]).addScaledVector(axis,-h*i);
       if(ridden){
         let u=i/fixed;
         v.copy(chain[0]).lerp(point,u).addScaledVector(axis,(2.9-h*fixed)*u);
         v.y-=.59*u+.22*sin(u*PI)
       }
     }else if(ridden){
       const u=(i-fixed)/(n-fixed);
       // Keep the saddle tangent aligned with the rider, even during a stationary turn.
       v.copy(chain[fixed]).addScaledVector(axis,-h*(i-fixed));
       v.y-=.53*Math.sin(u*4.1)+.23*Math.sin(u*9.6-3*t)*u
     }else{
       if(reset)v.copy(chain[i-1]).addScaledVector(axis,-h);
       rear.subVectors(chain[i-1],chain[i-2]).normalize();
       v.sub(chain[i-1]).normalize();
       v.lerp(rear,v.dot(rear)<.35?.85:.33).normalize().multiplyScalar(h).add(chain[i-1])
     }
   }
   first=false;skin(24,t,24-p.span,1);trail(24,t,24-p.span,.75)
 },dispose(){g.removeFromParent();g.traverse(o=>{o.geometry?.dispose();o.material?.dispose()})}}
}
window.makeMagic=function makeMagic(scene){
 const pool=new Map(),active=[];
 // Retain at most one mesh set for each spell, reuse for a second cast and dispose
 // both canvas and buffer resources on map unload. Idle spells are detached.
 function cast(kind,origin,direction){
   if(!Object.prototype.hasOwnProperty.call(cfg,kind))return false;
   let pulse=pool.get(kind);
   if(!pulse){pulse=spell(kind);pool.set(kind,pulse)}
   const index=active.indexOf(pulse);
   if(index!==-1)active.splice(index,1);
   if(active.length>=3)active.shift().g.removeFromParent();
   pulse.start(origin,direction);active.push(pulse);scene.add(pulse.g);
   return true
 }
 function update(dt){
   if(!(dt>0)||!Number.isFinite(dt))return;
   for(let j=active.length-1;j>=0;j--){
     const v=active[j];
     if(!v.tick(dt)){v.g.removeFromParent();active.splice(j,1)}
   }
 }
 function clear(){active.length=0;pool.forEach(v=>v.dispose());pool.clear()}
 return {cast,update,clear,companion:ridden=>livingDragon(scene,ridden)};
};
})();

