(async()=>{
'use strict';
const T=THREE,V=T.Vector3,$=id=>document.getElementById(id),pi=Math.PI,rad=pi/180,clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
let busy=true,halt=false,removed=false;
const cfg={steps:['四谷坂道','春日 · 红扶手与石阶','spring'],lake:['水镜湖','晚霞 · 湖畔山城','dusk'],garden:['雨音庭园','细雨 · 茶亭与朱桥','rain'],city:['晴空新宿','暮色 · 屋顶与铁道','dusk'],coast:['汐见海岸','晴天 · 海滨电车','summer'],town:['朝雾小镇','初夏 · 和室与旧街','summer']};
Object.assign(cfg,kazeZones);
const android=/Android/i.test(navigator.userAgent),lite=android&&((navigator.deviceMemory||6)<=3||/sdk_gphone|emulator|Android.*x86/i.test(navigator.userAgent));
let pref={speed:1,view:3,volume:true,quality:lite?0:1,sens:1,radius:4.43,avatar:true,invertX:false,invertY:false,stickX:false,stickY:false,flightPitch:true};
// Prefer the app's own store on Android. Existing 1.0 saves and the standalone
// desktop version use Web Storage, which can be cleared independently by WebView.
const store=window.KazePreferences;
function loadPrefs(read){
 try{
  const data=JSON.parse(read()||'null');
  if(data&&typeof data==='object'&&!Array.isArray(data)){Object.assign(pref,data);return true}
 }catch{}
 return false
}
if(!loadPrefs(()=>store?.read()))loadPrefs(()=>localStorage.getItem('kaze.prefs'));
// In 2.0 a single switch controlled both buses. Preserve a previously muted game.
if(typeof pref.spellVolume!=='boolean')pref.spellVolume=!!pref.volume;
function save(){
 const data=JSON.stringify(pref);
 try{
  if(store){if(store.write(data))return true}
  else{localStorage.setItem('kaze.prefs',data);return true}
 }catch{}
 console.warn('无法保存偏好');
 window.setTimeout(()=>ui.hint('无法保存设置，改动仅本次有效'),100)
 return false
}
const query=new URLSearchParams(location.search),state={pref,cfg,id:'steps',weather:'spring',flying:false,menu:'',place:0,keys:new Set(),joy:[0,0],rise:0,drop:0,yaw:0,pitch:0,pos:new V(),lastSpell:{},spots:[],hide:false,t:0};
const s=state,P=s.pos,dir=new V(),canvas=$('game');
window.K=s;
function error(e){console.error(e?.stack||e);$('loader').hidden=false;$('loadingText').textContent='场景载入失败 · '+(e?.message||String(e));$('loader').onclick=()=>location.reload()}
addEventListener('error',e=>{if(e.error)error(e.error)});addEventListener('unhandledrejection',e=>error(e.reason));
try{
const renderer=new T.WebGLRenderer({canvas,antialias:false,alpha:false,powerPreference:'high-performance',stencil:false});window.gameRenderer=renderer;
renderer.outputColorSpace=T.SRGBColorSpace;renderer.info.autoReset=false;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(55,1,.054,525);cam.rotation.order='YXZ';
const sky=atmosphere(scene,renderer,cam),render=cinema(renderer,scene,cam,sky),magic=makeMagic(scene),audio=window.kazeSound?.();
const hero=new T.Group(),loader=new GLTFLoader(),models={};scene.add(hero);
let quality=pref.quality,environment,area,far,avatar,current,distance=pref.radius,fall=0,anim='Idle',casting=0,facing=0,vy=0,speed=0;
const contact=Land.tex(96,96,(c)=>{let g=c.createRadialGradient(48,48,0,48,48,48);g.addColorStop(0,'#1b2035d5');g.addColorStop(.43,'#25304881');g.addColorStop(1,'#2d304000');c.fillStyle=g;c.fillRect(0,0,96,96)});
const shade=new T.Mesh(new T.PlaneGeometry(.94,.71),new T.MeshBasicMaterial({map:contact,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1}));
shade.rotation.x=-pi*.5;scene.add(shade);
function resize(){
 let w=innerWidth||document.documentElement.clientWidth,h=innerHeight||document.documentElement.clientHeight;
 let ratio=Math.min([1.32,1.96,2.84][pref.quality],Math.sqrt([408000,android?790000:1370000,2370000][pref.quality]/(w*h)));
 if(query.has('pixel'))ratio=Number(query.get('pixel'));
 renderer.setSize(Math.round(w*ratio),Math.round(h*ratio),false);cam.aspect=w/h;cam.fov=w<h?69:clamp(58-(w/h-1.77)*8,49,62);cam.updateProjectionMatrix();
 renderer.shadowMap.enabled=pref.quality>0;renderer.shadowMap.needsUpdate=true
}
addEventListener('resize',resize);resize();
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();halt=true;$('loader').hidden=false;$('loadingText').textContent='正在恢复图形设备…'});
canvas.addEventListener('webglcontextrestored',()=>location.reload());
async function model(){
 let name=pref.quality===0||android&&pref.quality<2?'LOD1':'Toon';
 if(!models[name]){
   let m=await loader.loadAsync('A77_'+name+'.glb'),mix=new T.AnimationMixer(m.scene);
   const acts={};for(let clip of m.animations){let a=mix.clipAction(clip);a.play();a.weight=clip.name==='Idle'?1:0;acts[clip.name]=a}
   m.scene.traverse(o=>{
    if(o.isMesh){o.frustumCulled=false;o.castShadow=false;
     if(o.material.map)o.material.map.anisotropy=3;
     if(o.material.map&&o.material.map.image?.width<=128){o.material.map.generateMipmaps=false;o.material.map.minFilter=T.LinearFilter;o.material.map.needsUpdate=true}
    }
   });m.scene.visible=false;hero.add(m.scene);models[name]={mesh:m.scene,mix,acts,arm:m.scene.getObjectByName('UpperArmR'),wrist:m.scene.getObjectByName('HandR')};
 }
 if(avatar)avatar.mesh.visible=false;avatar=models[name];avatar.mesh.visible=true;
}
function dispose(k){
 if(!k)return;scene.remove(k.root);
 let materials=new Set(Object.values(k.palette)),geos=new Set(),textures=new Set();
 k.root.traverse(o=>{if(o.geometry)geos.add(o.geometry);if(o.isInstancedMesh)o.dispose();if(o.material)for(let m of [o.material].flat())materials.add(m)});
 materials.forEach(m=>{if(m?.map)textures.add(m.map);m?.userData?.maps?.forEach(x=>textures.add(x));if(m?.uniforms)for(let a of Object.values(m.uniforms))if(a.value?.isTexture)textures.add(a.value);m?.dispose()});
 geos.forEach(g=>g.dispose());textures.forEach(t=>t.dispose())
}
const idle=()=>new Promise(res=>requestAnimationFrame(()=>requestAnimationFrame(res)));
async function travel(id,spot=0){
 exitTour();
 if(!Object.prototype.hasOwnProperty.call(cfg,id))id='steps';busy=true;s.ready=false;ui.close();ui.release();s.riders.clear();magic.clear();api.fx?.clear();
 const loading=$('loader');loading.hidden=false;$('loadingText').textContent='正在前往 '+cfg[id][0];
 await idle();
 if(!environment||id!==s.id){
  area?.dispose?.();dispose(environment);s.id=id;environment=null;area=null;far=null;
  let k=Land.newKit(id,1234+Object.keys(cfg).indexOf(id)*337);environment=k;
  let district;
  try{district=kazeZones[id]?await kazeZoneBuild(id,k,s):(id==='garden'||id==='lake')?natureWorld(id,k):streets(id,k)}
  catch(e){
   if(!kazeZones[id])throw e;
   console.error(e);
   if(s.duel?.active)s.duel.leave('地图加载失败');
   busy=false;await travel('steps');ui.hint(e.message||'地图加载失败，已回到四谷',5000);return false
  }
  area=district;s.area=area;cam.far=district.far||525;cam.updateProjectionMatrix();
  $('loadingText').textContent='整理街景与地形';if(android)await idle();
  far=kazeZones[id]?{query:()=>null,draw:()=>{}}:endless(id,k);if(!district.noBatch)Land.batch(k.root);scene.add(k.root);
  s.spots=district.spots;s.weather=cfg[id][2];s.mapData=k;
 }
 setWeather(s.weather);go(spot);$('loadingText').textContent='点亮'+cfg[id][0]+'的天空';
 await idle();busy=false;step(1/60);loading.hidden=true;s.ready=true;s.revision=(s.revision||0)+1;return true;
}
function go(i){
 exitTour();
 s.riders.clear();
 area.onPlace?.(i);
 const row=s.spots[i]||s.spots[0];let [label,x,z,yaw,pitch,y,f]=row;
 casting=0;s.place=i;s.name=label;s.yaw=yaw*rad;s.pitch=pitch*rad;
 P.set(x,typeof y==='number'?y:area.ground(x,z,0),z);
 facing=pi-s.yaw;hero.rotation.y=facing;vy=0;speed=0;vel.setScalar(0);s.flying=!!f;distance=pref.radius;
 far.draw(x,z);ui.release();ui.refresh();ui.close();renderer.shadowMap.needsUpdate=true;
}
function setWeather(v){
 s.weather=v;sky.set(v,environment,area);
 audio?.state(s.id,v);
 if(avatar)avatar.mesh.traverse(o=>{if(o.isMesh)o.material.color.setHex(v==='night'?0xbcc4ee:v==='dusk'?0xffd3c1:v==='rain'?0xdee6ff:0xffffff)});
 ui.refresh()
}
const none=[];
function support(x,z,y,body=.165,view=false){
 const distant=far.query(x,z),list=distant?distant.list:environment.grid.get(Math.floor(x/8)+','+Math.floor(z/8))||none;
 const surface=area.surface?.(x,z,y);
 let floor=distant?distant.height:surface?.floor??area.ground(x,z,y);
 let ceiling=surface?.ceiling??Infinity,wall=ceiling<y+(view?.06:1.54),roof=-Infinity;
 let X=distant?distant.x:x,Z=distant?distant.z:z;
 for(let i=0;i<list.length;i++){
   let q=list[i],dx=X-q.x,dz=Z-q.z;
   if(Math.abs(dx*q.c-dz*q.s)>q.w+body||Math.abs(dx*q.s+dz*q.c)>q.d+body)continue;
   let head=y+(view?.06:1.54);
   if(q.b>=head){ceiling=Math.min(ceiling,q.b);continue}
   if(y>=q.t-(view?0:.31)){floor=Math.max(floor,q.t);roof=Math.max(roof,q.t)}
   else if(head>q.b+.025&&y<q.t-.035)wall=true
 }
 return {floor,wall,roof,ceiling}
}
function advance(dx,dz){
 for(let axis of ['x','z']){
  let d=axis=== 'x'?dx:dz;if(!d)continue;
  let a=support(P.x+(axis==='x'?d:0),P.z+(axis==='z'?d:0),P.y);
  if(!a.wall||support(P.x,P.z,P.y).wall)P[axis]+=d
 }
}
function toggleFlight(){
 if(s.menu||busy||s.duel?.locked||s.riders.driving)return;
 if(s.riders.riding){s.riders.interact();return}
 s.flying=!s.flying;vy=s.flying?2.72:0;
 if(s.flying)P.y=Math.min(P.y+.19,support(P.x,P.z,P.y).ceiling-1.55);
 ui.refresh();ui.hint(s.flying?(pref.flightPitch?'飞行　·　向上看可爬升，箭头控制高度':'平飞　·　使用箭头控制高度'):'步行　·　自动降落')
}
const movement=new V(),vel=new V(),target=new V(),point=new V();
function move(dt){
 let k=s.keys,num=(a,b)=>+(k.has(a)||k.has(b));
 let a=(pref.stickX?-1:1)*s.joy[0]+num('KeyD','ArrowRight')-num('KeyA','ArrowLeft'),b=(pref.stickY?1:-1)*s.joy[1]+num('KeyW','ArrowUp')-num('KeyS','ArrowDown');
 if(s.duel?.locked||s.riders.driving){a=0;b=0;vel.setScalar(0)}
 let mag=Math.max(1,Math.hypot(a,b));a/=mag;b/=mag;
 const yaw=s.yaw,p=s.pitch,fy=s.flying&&pref.flightPitch?Math.cos(p):1,top=s.riders.riding?(s.duel.active?s.duel.speed()*2.75:Math.min(55,pref.speed*13)):s.duel?.active?s.duel.speed()*(s.flying?1.28:1)*(k.has('ShiftLeft')?1.13:1):pref.speed*(s.flying?6.5:1.43)*(k.has('ShiftLeft')?1.68:1);
 movement.set(b*Math.sin(yaw)*fy+a*Math.cos(yaw),0,-b*Math.cos(yaw)*fy+a*Math.sin(yaw)).multiplyScalar(top);
 vel.lerp(movement,1-Math.exp(-15*dt));if(vel.lengthSq()<.00018)vel.setScalar(0);
 const prevX=P.x,prevZ=P.z;
 let count=Math.max(1,Math.ceil(vel.length()*dt/.125));
 for(let i=0;i<count;i++)advance(vel.x*dt/count,vel.z*dt/count);
 let a0=support(P.x,P.z,P.y);
 if(s.flying){
  let lift=s.duel?.locked||s.riders.driving?0:clamp(s.rise-s.drop+num('Space','KeyE')-num('KeyQ','ControlLeft'),-1,1);
  let goal=lift?lift*top*.761:pref.flightPitch?b*Math.sin(p)*top:0;
  if(!s.riders.driving&&!lift&&!b&&P.y-a0.floor<1.61)goal=Math.max(goal,Math.min(3.68,(1.62+a0.floor-P.y)*2.61));
  vy+=(goal-vy)*(1-Math.exp(-6.9*dt));
  P.y=Math.max(a0.floor+.16,Math.min(a0.ceiling-1.55,P.y+dt*vy))
 }else{
  if(P.y>a0.floor+.34){vy=Math.max(-27,vy-21*dt);P.y=Math.max(a0.floor,P.y+vy*dt)}
  else{vy=0;P.y=Math.max(a0.floor-.029,P.y+(a0.floor-P.y)*(1-Math.exp(-32*dt)))}
 }
 speed=Math.hypot(P.x-prevX,P.z-prevZ)/Math.max(.001,dt);
 let next=s.riders.riding?'Idle':s.flying?'Flight':speed>.079?speed>2.04?'Run':'Walk':'Idle';
 let angle=speed>.091?Math.atan2(vel.x,vel.z):facing;
 if(s.flying||casting>.04||pref.view===1)angle=pi-yaw;
 facing+=Math.atan2(Math.sin(angle-facing),Math.cos(angle-facing))*(1-Math.exp(-14*dt));
 hero.rotation.y=facing;hero.position.copy(P); hero.visible=pref.avatar&&pref.view===3;
 if(s.flying)hero.position.y+=.04*Math.sin(s.t*2.19);
 if(s.riders.riding)hero.position.y-=.32;
 shade.position.set(P.x,a0.floor+.031,P.z);shade.rotation.x=s.id==='steps'&&Math.abs(P.x)<2.09&&P.z<0&&P.z>-16.8&&(-P.z)%6<4.8?-pi/2-Math.atan(.53125):-pi/2;shade.material.opacity=Math.max(0,.695-(P.y-a0.floor)*.251);shade.visible=hero.visible&&shade.material.opacity>.001;
 if(avatar){
   for(let [key,act] of Object.entries(avatar.acts)){
    act.weight+=((next===key?1:0)-act.weight)*(1-Math.exp(-12*dt));
    act.timeScale=key==='Walk'?clamp(speed/.92,.5,1.88):key==='Run'?clamp(speed/2.66,.75,2.04):1;
   }
   avatar.mix.update(dt);anim=next;
   if(s.riders.riding){
    // Bend the hips and knees in model space while keeping the torso upright.
    for(const side of ['L','R']){
      const leg=avatar.mesh.getObjectByName('Thigh'+side),shin=avatar.mesh.getObjectByName('Shin'+side);
      if(!leg||!shin)continue;
      for(const [bone,angle] of [[leg,-.94],[shin,1.31]]){
        const basis=bone.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(hero.quaternion);
        const axis=new V(1,0,0).applyQuaternion(basis);
        bone.quaternion.premultiply(new T.Quaternion().setFromAxisAngle(axis,angle))
      }
    }
   }
   if(casting>0&&avatar.arm&&!s.flying){
    let m=avatar.arm;hero.updateMatrixWorld(true);
    const shoulder=m.getWorldPosition(new V()),tip=m.children[0]?.getWorldPosition(new V());
    if(tip){let inv=m.parent.getWorldQuaternion(new T.Quaternion()).invert();
      let f=tip.sub(shoulder).normalize().applyQuaternion(inv),v=new V(Math.sin(s.yaw),.168,-Math.cos(s.yaw)).normalize().applyQuaternion(inv);
      let q=new T.Quaternion().setFromUnitVectors(f,v).multiply(m.quaternion);m.quaternion.slerp(q,Math.sin(pi*casting/.78)**.46)}
   }
 }
 casting=Math.max(0,casting-dt);audio?.update(dt,speed,s.flying);s.speed=speed
}
function camera(){
 if(s.riders.camera(cam))return;
 const {yaw}=s,pitch=s.riders.riding&&pref.view===3?clamp(s.pitch-.32,-1.28,.21):s.pitch;dir.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch));
 let fp=pref.view===1;target.copy(P);target.y+=fp?1.557:s.duel.active?1.83:1.467;
 if(!fp&&(s.duel.active||s.riders.riding)){
   // Leave a clear line from the crosshair to the opposing mage.
   const shift=s.riders.riding?1.08:Math.min(.72,pref.radius*.21);
   const x=P.x+Math.cos(yaw)*shift,z=P.z+Math.sin(yaw)*shift;
   if(!support(x,z,target.y,.1,true).wall){target.x=x;target.z=z}
 }
 if(fp){cam.position.copy(target);cam.position.y+=Math.min(.019,speed*.012)*Math.sin(s.t*11)*(s.flying?0:1)}
 else{
  let length=s.riders.riding?Math.max(7.4,pref.radius):pref.radius;
  for(let d=.22;d<=length;d+=.117){
    point.copy(target).addScaledVector(dir,-d);
    let test=support(point.x,point.z,point.y,.075,true);
    if(test.wall||point.y<test.floor+.15){length=Math.max(.165,d-.165);break}
  }
  distance=length<distance?length:Math.min(length,distance+.14); 
  cam.position.copy(target).addScaledVector(dir,-distance);if(distance<1.02)hero.visible=false;
  if(s.riders.riding&&distance>4){
    const offset=point.copy(cam.position).addScaledVector(new V(Math.cos(yaw),0,Math.sin(yaw)),distance*.54);
    offset.y+=1.6;
    if(!support(offset.x,offset.z,offset.y,.1,true).wall){
      cam.position.copy(offset);cam.lookAt(target);cam.updateMatrixWorld();return
    }
  }
 }
 cam.rotation.set(pitch,-yaw,0,'YXZ');cam.updateMatrixWorld();
}
function cast(kind){
 if(busy||s.menu||!s.ready)return;
 if(s.spells.use(kind))casting=.78
}
function place(pos,yaw=s.yaw,fly=false){
 P.copy(pos);s.yaw=yaw;s.pitch=-.063;s.flying=fly;vy=0;speed=0;vel.setScalar(0);
 facing=pi-yaw;hero.position.copy(P);hero.rotation.y=facing;ui.release();ui.refresh();
 far.draw(P.x,P.z,cam);renderer.shadowMap.needsUpdate=true
}
// Keep player coordinates, movement state and the live simulation independent
// of the camera rail. Use real elapsed time even when rendering below 15 FPS.
let startedAt=0,pauseAt=null;
const tourView=$('flightView'),progress=tourView.querySelector('i');
function resumeMusic(){
 if(pref.volume&&s.touring&&!halt)area.music.play().catch(()=>{})
}
function tour(){
 if(!s.ready||busy||s.menu||s.touring||!area.flight||s.duel.active||s.duel.waiting||s.riders.driving)return;
 if(s.riders.riding){ui.hint('请先离开坐骑');return}
 ui.clean(true);audio?.suspend();hero.visible=shade.visible=false;
 magic.clear();api.fx?.clear();tourView.hidden=false;
 s.touring=true;startedAt=performance.now();pauseAt=null;
 area.music.currentTime=0;resumeMusic();
 progress.style.transform='scaleX(0)'
}
function exitTour(){
 if(!s.touring)return;
 s.touring=false;tourView.hidden=true;area.music.pause();pauseAt=null;
 ui.clean(false);resize();area.update(0);if(!halt)audio?.resume()
}
function step(dt){
 if(s.touring){
   const seconds=((pauseAt??performance.now())-startedAt)*.001;
   if(seconds<60){
     area.flight(seconds,cam);sky.update(s.t+seconds,cam.position);
     progress.style.transform='scaleX('+seconds/60+')';
     renderer.info.reset();render(pref.quality>0);return
   }
   exitTour()
 }
 s.t+=dt;move(dt);s.duel.tick(dt);camera();far.draw(P.x,P.z,cam);area.update?.(dt,s.t);sky.update(s.t,P);
 s.spells.tick(dt);magic.update(dt);ui.tick();renderer.info.reset();render(pref.quality>0)
}
let last=0;
function loop(ms){
 requestAnimationFrame(loop);let dt=clamp((ms-last)/1000,.001,.066);last=ms;
 if(busy||halt||document.hidden||s.menu&&!s.duel.online||s.frozen)return;
 step(dt)
}
function freeze(v){
 halt=v;ui.release();
 if(s.touring){
   if(v){pauseAt??=performance.now();area.music.pause()}
   else if(pauseAt!==null){startedAt+=performance.now()-pauseAt;pauseAt=null;resumeMusic()}
 }else if(v)audio?.suspend();else audio?.resume()
}
const api={tour,exitTour,move,camera,place,travel,go,cast,toggleFlight,save,setWeather,resize,step,cam,scene,support,sky,magic,audio,hero,renderer,async quality(n){pref.quality=n;save();resize();await model();setWeather(s.weather)},restore(){if(s.duel.active){ui.hint("对战中不能自由传送");return}go(s.place)}};
s.api=api;
const ui=window.interfaceFor(s,api);api.ui=ui;api.fx=makeTides(scene,s);
s.spells=kazeGrimoire(s,api);
s.duel=kazeDuel(s,api);s.riders=kazeRiders(s,api);
document.addEventListener('visibilitychange',()=>freeze(document.hidden));
addEventListener('kaze:pause',()=>freeze(true));addEventListener('kaze:resume',()=>freeze(false));
audio?.set(pref.volume,pref.spellVolume);
await Promise.all([model(),document.fonts.ready,window.paintReady]);
await travel(query.get('map')||'steps',Number(query.get('spot')||0));
if(query.has('first'))pref.view=1;
if(query.has('weather'))setWeather(query.get('weather'));
if(query.has('clean'))ui.clean(true);
ui.hint('右上角魔法书 · 第三组可骑乘和操控水龙',4400);
requestAnimationFrame(loop)
}catch(e){error(e)}
})();
