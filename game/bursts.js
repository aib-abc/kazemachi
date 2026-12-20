// Impact, splash and roof-fire effects. The GPU animates a fixed set of
// instanced meshes. Only the event's clock is updated each simulation step.
window.kazeBursts=function(scene,s){
 'use strict';
 const T=THREE,active=[],sources=new Map();
 const modes={fire:0,water:1,muzzle:2,rift:3,burn:4};
 const life=[2.5,1.93,1.04,1.14,14];
 const vs=`
 attribute vec4 seed;
 uniform float t,age;
 uniform int mode;
 const float tau=6.2831853;
 const float pi=3.14159265;
 const vec3 up=vec3(0.,1.,0.);
 varying vec4 ink;
 varying vec3 norm,ray;
 vec3 radial(float a){return vec3(cos(a),0.,sin(a));}
 float sat(float x){return clamp(x,0.,1.);}
 float pulse(float x){return sin(pi*sat(x));}
 float outCubic(float x){return 1.-pow(1.-sat(x),3.);}
 void emitPoint(vec3 p,vec3 n,vec4 c){
   ink=c;
   vec4 eye=modelViewMatrix*vec4(p,1.);
   norm=normalMatrix*n;
   ray=-eye.xyz;
   gl_Position=projectionMatrix*eye;
 }
 void main(){
   float f=seed.x,b=seed.y,c=seed.z,d=seed.w;
   float a=f*tau;
   bool wet=mode==1,small=mode==2,rift=mode==3,roof=mode==4;
 `;
 const fs=`
 varying vec4 ink;
 varying vec3 norm,ray;
 uniform float t,age;
 uniform int mode;
 void main(){
   vec3 rgb=ink.rgb;
   float alpha=ink.a;
   vec3 N=normalize(norm);
   float edge=abs(dot(normalize(ray),N));
   float shade=dot(N,vec3(-.45,.75,.48));
 `;
 const end=`
   gl_FragColor=vec4(rgb,alpha);
   #include <colorspace_fragment>
 }`;

 // Expanding lobes change from yellow to a red-edged soot cloud. Roof
 // smoke has a separate birth rate, rises, spreads, and drifts downwind.
 const cloud=[`
   vec3 center;
   float r,heat;
   float angle=35.*b+14.*f;
   if(roof){
     float period=3.1+1.6*c;
     float u=fract(t/period+f),born=t-u*period;
     float on=smoothstep(-.15,.3,born)*(1.-smoothstep(8.,11.2,born));
     float drift=u*(1.+3.*u);
     center=radial(angle+u*1.2)*(1.1+u*1.8)*(.35+d);
     center+=vec3(drift*1.37,2.55+u*(11.+4.*c),drift*.55);
     r=(.89+.76*b)*(1.+1.25*u)*on*outCubic(u*7.)*(1.-smoothstep(.63,1.,u));
     heat=.36*(1.-smoothstep(0.,.3,u));
   }else{
     float u=sat((age-.064*d)/(.72+.21*c));
     float e=outCubic(u*4.);
     float spread=small?.69:wet?2.15:2.82;
     center=radial(angle)*spread*(.22+.95*c)*e;
     center.y=(b-.33)*spread*1.6*e+(wet?-5.5*u*u:(small?2.:5.)*u);
     center.x+=u*u*(small?.73:2.);
     r=(small?.54:wet?1.25:2.03)*(.55+.68*d)*e*(1.-smoothstep(wet?.27:.44,1.,u));
     heat=wet?-1.:1.-smoothstep(.05,.48,u+.12*d);
   }
   vec3 n=normal;
   float ripple=sin(position.x*6.+angle+t*2.)*cos(position.z*7.-t+position.y*4.);
   emitPoint(center+r*position*(1.+.116*ripple),n,vec4(heat,b,ripple,1.));
 }`,`
   float heat=ink.x;
   float band=shade+.22*ink.z;
   if(heat<-.01){
     rgb=mix(vec3(.012,.11,.52),vec3(.01,.54,.91),step(-.28,band));
     rgb=mix(rgb,vec3(.055,.92,1.),step(.28,band));
     rgb=mix(rgb,vec3(.83,1.53,1.7),max(step(.7,band),1.-step(.25,edge)));
   }else{
     vec3 dark=mode==2?vec3(.21,.19,.18):vec3(.034,.029,.051);
     rgb=mix(dark,vec3(.115,.097,.13),step(-.29,band));
     rgb=mix(rgb,vec3(.24,.211,.224),step(.31,band));
     rgb=mix(rgb,vec3(.41,.36,.33),step(.72,band));
     float h=heat*(1.09-.28*band+.11*ink.y)+.11*ink.z;
     rgb=mix(rgb,vec3(1.13,.046,.012),step(.33,h));
     rgb=mix(rgb,vec3(1.67,.26,.013),step(.57,h));
     rgb=mix(rgb,vec3(1.79,.89,.079),step(.78,h));
     rgb=mix(rgb,vec3(2.3,1.81,.72),step(1.1,h));
     rgb+=vec3(1.2,.21,.015)*heat*(1.-smoothstep(.12,.27,edge));
   }
 `];

 // Volumetric flame tongues, curved jets and the spiralling arcs of the
 // displacement rift. Geometry is swept along a different path per instance.
 const jets=[`
   float v=uv.y,h=uv.x*tau;
   vec3 center;
   float radius;
   vec3 n=radial(h),axis=radial(a);
   if(roof){
     float wave=t*(4.+c*2.)+32.*b;
     float alive=smoothstep(0.,.32,t)*(1.-smoothstep(7.8+c*2.,12.6,t));
     float height=(2.8+2.3*d+.43*sin(wave)+.24*sin(wave*2.4))*alive;
     float r=(.15+b*1.94)*(.58+.42*alive);
     center=axis*(r+.16*sin(wave-v*5.));
     center+=up*(v*height-.75);
     center.x+=v*(.62+.42*sin(wave*.97-v*5.)+.16*sin(11.*v-wave));
     center.z+=v*.36*cos(wave-v*5.3);
     radius=(.61+.55*d)*alive*pow(1.-v,.72)*(.91+.25*sin(v*11.-wave*1.7)+.15*sin(h*3.+wave));
   }else if(rift){
     float r=max(0.,1.-age);
     float theta=a+t*4.82+v*3.6;
     center=radial(theta)*(.4+1.7*r)*sin(pi*v)+up*(v*(2.7+1.3*b)-.33);
     radius=(.021+.041*d)*sin(pi*v)*pulse(age)*1.4;
   }else{
     float u=sat((age-.05*d)/(wet?.68+.22*c:.31+.12*c));
     float life=outCubic(u*3.),y=wet?(4.1+4.8*c):(2.+7.*c);
     float reach=wet?(3.5+3.3*b):(5.4+3.9*b);
     float k=v*life;
     center=axis*reach*k*(.8+.26*v)+up*(y*k*(1.2-.44*k)-k*u*u*(wet?9.:3.3));
     center+=radial(a+pi*.5)*sin(v*pi)*(.2+b)*(c-.4);
     radius=(wet?.46:.56)*(.56+b)*life*(1.-v*.85)*(1.-smoothstep(.26,1.,u));
     radius*=wet?(.74+.28*sin(14.*v-t*9.+d*20.)+.45*smoothstep(.73,1.,v)):1.;
     radius*=1.-smoothstep(.84,1.,v);
     vec3 tangent=normalize(axis*reach+up*(y*(1.2-.88*k)-u*u*(wet?9.:3.3)));
     vec3 side=cross(axis,up);
     n=side*cos(h)+cross(side,tangent)*sin(h);
   }
   emitPoint(center+n*radius,n,vec4(v,.5+.5*sin(h*3.+b*16.+v*7.-t*6.),d,1.));
 }`,`
   float v=ink.x;
   if(mode==1){
     rgb=mix(vec3(.012,.19,.63),vec3(.026,.71,1.16),step(-.03,shade));
     rgb=mix(rgb,vec3(.13,1.29,1.63),step(.48,shade));
     rgb=mix(rgb,vec3(1.45,1.88,2.),max(step(.83,v+.11*ink.y),1.-step(.27,edge)));
   }else if(mode==3){
     rgb=mix(vec3(.23,.008,1.06),vec3(1.41,.61,2.1),step(.66,edge));
   }else{
     float q=(1.-v)*.84+edge*.21+ink.y*.24-.07*shade;
     rgb=mix(vec3(1.23,.035,.007),vec3(1.85,.26,.009),step(.48,q));
     rgb=mix(rgb,vec3(2.,.88,.032),step(.73,q));
     rgb=mix(rgb,vec3(2.5,1.77,.53),step(1.,q));
   }
 `];

 // Ballistic flecks stretch in the direction of travel. A displaced actor
 // instead leaves a contracting halo of amethyst slivers.
 const flecks=[`
   float theta=a+14.*c;
   vec3 center,velocity;
   float radius,stretch;
   if(roof){
     float u=fract(t/(1.3+1.5*b)+f);
     radius=(.023+.065*d)*pulse(u)*smoothstep(0.,.6,t)*(1.-smoothstep(9.,12.7,t));
     center=radial(theta+u*2.)*(1.4+2.4*b)+vec3(u*u*3.,.45+u*(4.7+5.*d),.5*u);
     velocity=up+radial(theta+t*3.)*.42;
     stretch=2.16;
   }else if(rift){
     float u=outCubic(age),theta2=theta+t*3.;
     center=radial(theta2)*(1.-u)*(2.2+d)+up*(.2+b*2.+age*.9);
     velocity=up+radial(theta2+pi*.5);
     radius=(.026+.059*c)*pulse(age);
     stretch=3.1;
   }else{
     float u=sat((age-.058*c)/(.53+.42*b));
     vec3 launch=radial(theta)*(4.+d*13.)+up*((wet?3.6:-3.)+c*(wet?17.:24.));
     vec3 gravity=up*(wet?39.:34.);
     float delay=small?.22:wet?1.:.98;
     center=(launch*u-.5*gravity*u*u)*delay;
     velocity=launch-gravity*u;
     radius=(.045+.084*d)*(wet?1.12:small?.48:.81)*outCubic(u*6.)*(1.-smoothstep(.48,1.,u));
     stretch=(wet?1.12:2.7)+.13*length(velocity);
   }
   vec3 aim=normalize(velocity),right=normalize(cross(aim,up)),front=cross(right,aim);
   vec3 p=position*radius;
   emitPoint(center+right*p.x+aim*p.y*stretch+front*p.z,normal,vec4(b,c,d,1.));
 }`,`
   if(mode==1)rgb=mix(vec3(.035,.64,1.08),vec3(.91,1.67,1.91),step(.43,ink.x+shade*.32));
   else if(mode==3)rgb=mix(vec3(.66,.12,1.8),vec3(1.53,.92,2.1),step(.5,ink.z+shade*.5));
   else rgb=mix(vec3(1.9,.23,.007),vec3(2.4,1.61,.28),step(.41,ink.y+shade*.26));
 `];

 // Shock rings expand in 3D, with a serrated foam curtain for the splash.
 const rings=[`
   float h=uv.x*tau,v=uv.y;
   float u=sat(age/(rift?.99:wet?.74:.45));
   float radius=(rift?2.3:wet?5.9:7.45)*outCubic(u);
   float wave=sin(h*17.+t*4.)*.3+sin(h*35.-t*3.)*.21+sin(h*6.+t*1.7)*.44;
   float r=radius*(.9+f*.35)+wave*.23;
   float edgeY=0.;
   if(wet){
     r+=v*(.53+wave*.39);
     edgeY=v*(2.25+wave*1.83)*pulse(u);
   }else r+=v*(rift?.082:.22)*(.84+wave*.25);
   if(rift)r*=1.-smoothstep(.43,1.,age);
   vec3 dir=radial(h),p=dir*r+up*(edgeY+.13+f*.27);
   if(rift)p.y+=1.63*f+r*.61*sin(h+f*tau+t*4.);
   else p.y+=r*.168*(sin(h+f*tau)+.5);
   emitPoint(p,up,vec4(v,wave,f,(1.-smoothstep(.41,1.,u))*outCubic(u*9.)));
 }`,`
   if(mode==1){
     rgb=mix(vec3(.011,.44,1.),vec3(.032,.89,1.16),step(.46,ink.x+.16*ink.y));
     rgb=mix(rgb,vec3(1.5,1.8,1.9),step(.78,ink.x+ink.y*.18));
     alpha*=.77;
   }else rgb=mode==3?vec3(.68,.087,1.7):vec3(2.05,.81,.11);
 `];
 const flash=[`
   float u=sat(age/(rift?.8:small?.3:.21));
   float radius=(wet?5.:rift?1.97:small?1.73:6.4)*(.48+.52*outCubic(u*2.));
   vec3 p=position*radius;
   if(rift){p.y*=2.;p.y+=1.;}
   emitPoint(p,normal,vec4(1.,1.,1.,pow(1.-u,2.)));
 }`,`
   rgb=mode==1?vec3(.21,1.7,2.4):mode==3?vec3(1.31,.42,2.8):vec3(2.3,1.68,.36);
   alpha*=edge*edge*(mode==3?.37:.69);
 `];

 // Static UV grids wrap around each jet. Every variant shares the same
 // attribute buffers across active instances of that effect.
 function source(type,lite,count){
   const key=type+'-'+count+'-'+(+lite);
   if(sources.has(key))return sources.get(key);
   const raw=type==='jets'?new T.PlaneGeometry(1,1,lite?6:9,lite?10:16):
     type==='rings'?new T.PlaneGeometry(1,1,lite?68:140,1):
     type==='flecks'?new T.OctahedronGeometry(1):
     new T.SphereGeometry(1,lite?9:13,lite?7:11);
   const g=new T.InstancedBufferGeometry();
   if(raw.index)g.setIndex(raw.index);
   for(const [name,attr]of Object.entries(raw.attributes))g.setAttribute(name,attr);
   let seed=4387;
   const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
   const params=new Float32Array(count*4);
   for(let i=0;i<count;i++)params.set([(i+.5)/count,rand(),rand(),rand()],4*i);
   g.setAttribute('seed',new T.InstancedBufferAttribute(params,4));
   g.instanceCount=count;sources.set(key,g);return g
 }
 function remove(index){
   const e=active.splice(index,1)[0];
   e.root.removeFromParent();
   for(const mesh of e.root.children)mesh.material.dispose()
 }
 function spawn(pos,kind,scale){
   const mode=modes[kind],lite=s.pref?.quality===0,roof=mode===4;
   if(!Number.isInteger(mode)||!pos?.isVector3)return;
   const limit=roof?(lite?4:7):(lite?6:11);
   let count=0;
   for(let i=active.length-1;i>=0;i--){
     const prev=active[i];
     if(prev.roof!==roof)continue;
     if(roof&&prev.root.position.distanceToSquared(pos)<4){
       prev.t=Math.min(1.6,prev.t);return
     }
     if(++count>=limit)remove(i)
   }
   const root=new T.Group(),uniforms={t:{value:0},age:{value:0},mode:{value:mode}};
   root.name='burst-'+kind;root.position.copy(pos);root.scale.setScalar(scale);
   function layer(type,program,n,blend=0){
     const g=source(type,lite,lite&&n>=8?Math.ceil(n*.57):n);
     const m=new T.ShaderMaterial({
       uniforms,vertexShader:vs+program[0],fragmentShader:fs+program[1]+end,
       transparent:!!blend,depthWrite:!blend,forceSinglePass:true,
       blending:blend===2?T.AdditiveBlending:T.NormalBlending,
       side:type==='jets'||type==='rings'||type==='flash'?T.DoubleSide:T.FrontSide,
       toneMapped:false
     });
     const obj=new T.Mesh(g,m);obj.frustumCulled=false;obj.renderOrder=blend?20+blend:0;root.add(obj)
   }
   if(mode!==3)layer('cloud',cloud,roof?23:mode===2?8:17);
   if(mode!==2)layer('jets',jets,roof?18:mode===3?7:16);
   layer('flecks',flecks,roof?72:mode===2?34:mode===3?54:113);
   if(!roof){
     if(mode!==2)layer('rings',rings,mode===1?1:mode===3?3:2,1);
     layer('flash',flash,1,2)
   }
   active.push({root,roof,t:0,life:life[mode],uniforms});
   scene.add(root)
 }
 function update(dt){
   if(!Number.isFinite(dt)||dt<=0)return;
   for(let i=active.length-1;i>=0;i--){
     const e=active[i];
     e.t+=dt;
     if(e.t>=e.life){remove(i);continue}
     e.uniforms.t.value=e.t;e.uniforms.age.value=e.t/e.life
   }
 }
 function clear(){
   while(active.length)remove(active.length-1);
   for(const g of sources.values())g.dispose();
   sources.clear()
 }
 return {blast:(p,kind)=>spawn(p,kind,1),burn:(p,scale=1)=>spawn(p,'burn',Math.max(1,Math.min(2,scale))),update,clear}
};
