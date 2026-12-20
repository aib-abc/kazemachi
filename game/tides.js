// Additional real-time spells. Local -Z is the direction of travel.
window.makeTides=function(scene,s){
 const T=THREE,pi=Math.PI,tau=2*pi,events=[],{sin,cos,min,max}=Math;
 const tint={portal:0x72fff2,exile:0xe481ff,blink:0x97deff,shield:0xffdc89,heal:0x6cffa5,ice:0x92faff,meteor:0xff893f,tsunami:0x55ecff,hit:0xffefbd};
 function drop(e){
   e.g.removeFromParent();const disposed=new Set();
   e.g.traverse(o=>{if(o.isInstancedMesh)o.dispose();for(const x of [o.geometry,o.material])if(x&&!disposed.has(x)){disposed.add(x);x.dispose()}});
 }
 function cast(kind,origin,dir=new T.Vector3(0,0,-1),hold=false){
   const color=tint[kind]||0xffffff,g=new T.Group(),parts=[],run=[];
   const life=hold?Infinity:({shield:2.5,portal:1.65,hit:.44,heal:1.65,blink:.76,tsunami:2.62,ice:1.55,meteor:2})[kind]||1.32;
   const e={g,life,t:0,run,parts,hold};
   g.position.copy(origin);g.rotation.y=Math.atan2(-dir.x,-dir.z);scene.add(g);
   function shape(geo,c,alpha=1,glow=false,wireframe=false){
     const m=new T.MeshBasicMaterial({color:c,transparent:true,depthWrite:false,side:T.DoubleSide,wireframe,
        blending:glow?T.AdditiveBlending:T.NormalBlending});
     const mesh=new T.Mesh(geo,m);g.add(mesh);parts.push([m,alpha]);return mesh
   }
   const seal=new T.Group();g.add(seal);seal.position.y=.09;
   for(let r of [1.53,1.42,.83,.67]){
     const m=shape(new T.RingGeometry(r-.032,r,80),r>1?color:0xffffff,.96);
     m.rotation.x=-pi/2;seal.add(m)
   }
   const runeGeo=new T.BufferGeometry(),points=[];
   for(let i=0;i<24;i++){
     const a=i*tau/24;
     for(const [b,r] of [[-.047,1.18],[0,1.35],[.047,1.18],[.047,1.18],[0,i%3===0?.72:1.04],[-.047,1.18]])
       points.push(cos(a+b)*r,0,sin(a+b)*r)
   }
   runeGeo.setAttribute('position',new T.Float32BufferAttribute(points,3));seal.add(shape(runeGeo,color,.94));
   for(let i=0;i<2;i++){
     let star=shape(new T.RingGeometry(.98,1.045,3,1,i*pi),color,.9,true);star.rotation.x=-pi/2;seal.add(star)
   }
   run.push((t,f)=>{seal.rotation.y=t*(kind==='exile'?-1.5:.8);seal.scale.setScalar(min(1,t*6)*(.96+.04*sin(6*t))*(kind==='hit'?.48:1))});
   if(kind==='tsunami'){
     // A rolling wave with bent crest, scalloped foam and striated backwash.
     const mesh=new T.Mesh(new T.PlaneGeometry(1,1,104,40),new T.ShaderMaterial({
       uniforms:{time:{value:0}},transparent:true,side:T.DoubleSide,depthWrite:false,
       vertexShader:`uniform float time; varying vec2 v;
       void main(){
        v=uv;float x=v.x*2.-1.,a=v.y,t=time;
        float k=smoothstep(0.,.53,t)*(1.-smoothstep(1.95,2.62,t));
        float r=sin(12.*x+t*4.)*.55+sin(31.*x-t*6.)*.25+sin(65.*x+t*9.)*.16;
        float h=6.9+r-.95*x*x;float w=(.63+.37*cos(1.52*x))*k;
        vec3 p=vec3(x*(6.+7.*smoothstep(0.,1.,t)),a*(h+1.26*sin(3.14*a))*w-.18,
         6.*pow(1.-a,3.)-3.25*pow(a,6.)+r*.62+2.*x*x-17.*t-.5);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
       }`,
       fragmentShader:`uniform float time; varying vec2 v;
       void main(){
        float x=v.x,a=v.y,t=time;
        float f=sin(x*87.+sin(a*9.-t*5.)*2.)+sin(x*257.+t*8.+a*5.)*.6+sin(x*335.-a*31.+t*11.)*.4;
        float b=sin(a*57.+f*1.4-t*7.)+sin(a*36.-t*12.+x*90.)*.4;
        vec3 col=mix(vec3(.01,.095,.42),vec3(.015,.85,.93),smoothstep(.06,.85,a+f*.1));
        col+=vec3(.15,.32,.42)*step(1.06,b)*(.25+a);
        col=mix(col,vec3(.82,1.,1.),smoothstep(.81,.89,a+.092*f+.04*b)+.6*(1.-smoothstep(.04,.18,a+.033*f)));
        gl_FragColor=vec4(col,.89*smoothstep(0.,.06,min(x,1.-x))*(1.-smoothstep(2.,2.62,t)));
        #include <colorspace_fragment>
       }`}));
     mesh.frustumCulled=false;g.add(mesh);run.push(t=>mesh.material.uniforms.time.value=t)
   }else if(kind==='shield'){
     const cover=shape(new T.IcosahedronGeometry(1.46,1),color,.18,true);
     const net=shape(new T.IcosahedronGeometry(1.465,1),0xffe69b,.62,false,true);
     net.position.y=cover.position.y=1;run.push(t=>{net.rotation.y=cover.rotation.y=t})
   }else if(kind==='ice'||kind==='meteor'){
     const ice=kind==='ice',geo=new T.OctahedronGeometry(1,0);
     for(let i=0;i<16;i++){
       let m=shape(geo,i%3?color:0xfff6d8,.95),a=i*2.4;
       m.rotation.z=sin(a)*.22;m.scale.set(.22,ice?1.85:1.14,.24);
       run.push((t,f)=>{
         const d=t-i*.029;
         m.visible=d>0;
         m.position.set(sin(a)*1.65,(ice?1.4:1+max(0,.74-d)*13)+dir.y*t*18,-t*(ice?22:17)+cos(a)*1.5);
         m.scale.y=ice?min(1.8,max(.01,d)*9):1.15
       })
     }
   }else if(kind==='portal'||kind==='exile'){
     const gate=shape(new T.TorusGeometry(1.2,.045,6,64),color,.95),inner=shape(new T.CircleGeometry(1.17,48),color,.23,true);
     run.push(t=>{
       const z=kind==='portal'?0:-t*30;
       gate.scale.y=inner.scale.y=1.26;
       gate.position.set(0,1.53+(kind==='exile'?dir.y*t*30:0),z);inner.position.copy(gate.position)
     })
   }
   const count=kind==='tsunami'?186:38,shard=new T.OctahedronGeometry(1);
   const spray=new T.InstancedMesh(shard,new T.MeshBasicMaterial({color:kind==='tsunami'?0xeaffff:color,transparent:true,depthWrite:false}),count);
   const o=new T.Object3D();spray.frustumCulled=false;parts.push([spray.material,.94]);g.add(spray);
   run.push((t,f)=>{
     for(let i=0;i<count;i++){
       let a=i*2.4+t,b=(i*.371+t*1.23)%1,r=sin(a*1.43)*.4+1;
       if(kind==='tsunami'){
         const x=sin(i*849.31),k=min(1,t*2,max(0,(2.6-t)*1.6));
         o.position.set(x*(6+7*min(1,t)),k*((6.5-x*x)*(.63+.37*cos(1.52*x))+sin(pi*b)*1.85+cos(a)),-t*17-b*4.2+2*x*x)
       }else o.position.set(r*cos(a),b*(kind==='heal'?3.7:2.38),r*sin(a)-(kind==='exile'?t*30:kind==='blink'?t*10:0));
       o.rotation.set(a,b*3,cos(a));o.scale.setScalar(.009+sin(b*pi)*(kind==='tsunami'?.125:.067));o.scale.y*=2.28;o.updateMatrix();spray.setMatrixAt(i,o.matrix)
     }
     spray.instanceMatrix.needsUpdate=true
   });
   if(events.length>=15){const i=events.findIndex(x=>!x.hold);if(i>=0)drop(events.splice(i,1)[0])}
   events.push(e);return ()=>{e.life=0}
 }
 function update(dt){
   for(let i=events.length-1;i>=0;i--){
     const e=events[i],t=e.t+=dt;
     if(t>=e.life){drop(e);events.splice(i,1);continue}
     for(const [m,alpha]of e.parts)m.opacity=alpha*min(1,t*12,(e.life-t)*4);
     for(const fn of e.run)fn(t,t/e.life)
   }
 }
 return {cast,update,clear(){while(events.length)drop(events.pop())}}
};
