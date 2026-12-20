// Player-guided spells, dragon mounts and rampart batteries share a swept flight simulation.
window.kazeRiders=function(s,a){
 const T=THREE,V=T.Vector3,$=id=>document.getElementById(id),dir=(y,p)=>new V(Math.sin(y)*Math.cos(p),Math.sin(p),-Math.cos(y)*Math.cos(p));
 const trace=kazeTrace(s),effects=kazeBursts(a.scene,s),shots=new Map(),riders=[null,null],pilots=[null,null],stations=[-1,-1],targets=[null,null],loads=[0,0];
 const local=()=>s.duel?.local||0,guest=()=>!!local(),send=packet=>s.duel?.send(packet);
 const follow=$('followShot');let chase=null;
 follow.onclick=()=>{s.pref.followShot=s.pref.followShot===false;a.save();chase=null;refresh()};
 const buttons=$('actions'),action=$('engage'),stop=$('standDown'),caption=$('charge'),guns=()=>s.area?.guns||[];
 const finite=n=>Number.isFinite(n)&&Math.abs(n)<50000,vec=v=>Array.isArray(v)&&v.length===3&&v.every(finite);
 const me=i=>s.duel.active?s.duel.players[i]:{p:s.pos,yaw:s.yaw,fly:s.flying};
 const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
 let sequence=0,near=-1,stream=0,oldAim=null,paused=false;
 function angles(d){return [Math.atan2(d.x,-d.z),Math.asin(clamp(d.y,-1,1))]}
 function helm(i,d){
   const gun=guns()[stations[i]];if(!gun)return;
   const [yaw,pitch]=angles(d);targets[i]=[yaw,clamp(pitch,-.92,.85)];
   return gun.aim(...targets[i],0)
 }
 function station(i,index){
   const gun=guns()[index];
   if(i===local()&&(index>=0||stations[i]>=0)){
     chase=null;
     if(gun){oldAim=[s.yaw,s.pitch];s.yaw=gun.yaw;s.pitch=gun.pitch;a.ui.hint('拖动瞄准 · 点击开炮',2400)}
     else if(oldAim){[s.yaw,s.pitch]=oldAim;oldAim=null}
     a.ui.release()
   }
   stations[i]=gun?index:-1;targets[i]=gun?[gun.yaw,gun.pitch]:null
 }
 function ride(i,value){
   riders[i]?.dispose();riders[i]=value?a.magic.companion(true):null;
   if(i===local()&&value){
     const b=a.support(s.pos.x,s.pos.z,s.pos.y);
     s.pos.y=Math.max(s.pos.y,Math.min(b.floor+2.9,b.ceiling-1.6));s.flying=true;
     a.ui.refresh();a.ui.hint('御龙飞行 · 摇杆移动，拖动转向，羽翼下龙',2500)
   }
   if(value)a.audio?.cast('dragon')
 }
 function leaveRide(i){
   if(!riders[i])return;
   ride(i,false);if(!guest())send({k:'ride',i,on:false})
 }
 function mesh(kind){
   const g=new T.Group();a.scene.add(g);
   const rift=kind==='exile';
   function part(geo,color,alpha=1){
     const m=new T.Mesh(geo,new T.MeshBasicMaterial({color,transparent:alpha<1,opacity:alpha,depthWrite:alpha===1}));
     g.add(m);return m
   }
   part(new T.IcosahedronGeometry(rift?.31:.19,2),rift?0xffeaff:0xffd277);
   for(let j=0;j<3;j++){
     if(rift){let o=part(new T.TorusGeometry(.48+j*.075,.039,6,32),[0xec86ff,0xaa84ff,0xfff6ff][j]);o.rotation.y=j*1.05}
     let tail=part(new T.ConeGeometry((rift?.38:.22)*(1-j*.28),3.5-j*.92,10),rift?[0x8031ff,0xdb76ff,0xffffff][j]:[0xff4b16,0xffbf2e,0xfff4d8][j],.55+j*.2);
     tail.rotation.x=-Math.PI/2;tail.position.z=(3.5-j*.92)*.5
   }
   return {draw(p,d,t){
     g.position.copy(p);g.quaternion.setFromUnitVectors(new V(0,0,-1),d);g.rotateZ(t*8);
     if(rift)g.scale.setScalar(1+Math.sin(t*14)*.075)
   },dispose(){g.removeFromParent();g.children.forEach(o=>{o.geometry.dispose();o.material.dispose()})}}
 }
 function spawn(i,id,pos,d,uid=++sequence){
   const guided=id==='pilot',shell=id==='shell';
   const shot={i,id,uid,p:pos.clone(),d:d.clone().normalize(),v:shell?67:guided?12:30,t:0,
     body:guided?a.magic.companion(false):mesh(id)};
   shot.goal=shot.d.clone();shots.set(uid,shot);
   if(guided){
     pilots[i]=shot;
     if(i===local()){oldAim=[s.yaw,s.pitch];[s.yaw,s.pitch]=angles(shot.d);a.ui.release();a.ui.hint('拖动御龙 · 推摇杆加速 · 可提前引爆',2400)}
   }
   if(shell){loads[i]=2.1;effects.blast(pos,'muzzle');if(i===local()&&s.pref.followShot!==false)chase={shot,hold:null,delay:1.48}}
   else a.fx.cast('hit',pos);
   a.audio?.cast(shell?'cannon':guided?'dragon':'storm');
   if(!guest())send({k:'launch',i,id,uid,p:pos.toArray(),d:d.toArray()});
   return shot
 }
 function start(i,id,p,d){
   if(id==='ride'){
     ride(i,true);send({k:'ride',i,on:true});return
   }
   if(id==='pilot')leaveRide(i);
   const pos=p.clone();pos.y+=1.3;
   spawn(i,id,pos,d)
 }
 function remove(q){
   if(pilots[q.i]===q){
     pilots[q.i]=null;
     if(q.i===local()&&oldAim){[s.yaw,s.pitch]=oldAim;oldAim=null;a.ui.release()}
   }
   shots.delete(q.uid);q.body.dispose()
 }
 function burst(q,pos,roof,size){
   if(chase?.shot===q){chase.hold=(roof||pos).clone();chase.delay=1.55}
   remove(q);const kind=q.id==='pilot'?'water':q.id==='shell'?'fire':'rift';
   effects.blast(pos,kind);a.audio?.cast(kind==='rift'?'storm':'blast');
   if(roof)effects.burn(roof,size)
 }
 function impact(q,pos,house=null,hit=false){
   const {i,id,uid}=q;let roof,size;
   if(house&&id==='shell'){
     roof=house.getCenter(new V());roof.y=house.max.y-.72;
     size=clamp(house.getSize(new V()).length()*.084,1,2)
   }
   send({k:'burst',uid,p:pos.toArray(),roof:roof?.toArray(),size});
   burst(q,pos,roof,size);
   if(!s.duel.active)return;
   const victim=me(1-i),dist=victim.p.clone().add(new V(0,1,0)).distanceTo(pos);
   if(id==='exile'){if(hit)s.duel.harm(1-i,12,'exile');return}
   const radius=id==='shell'?7:5.6;
   if(dist<=radius)s.duel.harm(1-i,Math.round((id==='shell'?50:43)*clamp(1.27-dist/radius,.25,1)),id)
 }
 function cut(i){
   if(pilots[i])remove(pilots[i]);leaveRide(i);station(i,-1)
 }
 function operate(i,op,index,d){
   const actor=me(i);
   if(!actor||actor.away>0||s.duel.locked)return;
   if(op==='detonate'&&pilots[i])impact(pilots[i],pilots[i].p);
   if(op==='dismount')leaveRide(i);
   if(op==='exit'){station(i,-1);send({k:'gun',i,index:-1})}
   if(op==='enter'&&!pilots[i]&&!riders[i]&&guns()[index]&&stations[i]<0&&stations[1-i]!==index&&actor.p.distanceTo(guns()[index].pos)<4.8){
     station(i,index);send({k:'gun',i,index})
   }
   if(op==='shoot'&&stations[i]>=0&&loads[i]<=0&&d&&actor.p.distanceTo(guns()[stations[i]].pos)<5.5){
     const muzzle=helm(i,d);
     if(muzzle)spawn(i,'shell',muzzle,dir(...targets[i]))
   }
 }
 function command(op){
   const d=dir(s.yaw,s.pitch);
   if(guest())send({k:'operate',op,index:near,d:d.toArray()});
   else operate(0,op,near,d)
 }
 function interact(){
   const i=local();
   if(s.menu||!s.ready||s.duel.locked)return;
   if(pilots[i])command('detonate');
   else if(stations[i]>=0){if(loads[i]<=0)command('shoot')}
   else if(riders[i])command('dismount');
   else if(near>=0)command('enter')
 }
 const exit=()=>{if(stations[local()]>=0&&!s.menu)command('exit')};
 action.onclick=interact;stop.onclick=exit;
 function collision(q,end){
   const start=q.p,line=new T.Line3(start,end),delta=end.clone().sub(start);
   let first=trace(start,end,q.id==='shell'&&q.t<.095),house=null,hit=false;
   const ray=new T.Ray(start,delta.clone().normalize());
   let limit=first?first.distanceToSquared(start):delta.lengthSq()+.00001;
   const v=new V();
   for(const box of s.area.houses||[]){
     if(!ray.intersectBox(box,v))continue;
     const d=v.distanceToSquared(start);
     if(d<limit){limit=d;first=v.clone();house=box}
   }
   if(!first&&end.y<=s.area.ground(end.x,end.z,end.y))first=end.clone();
   if(s.duel.active){
     const p=me(1-q.i),c=p.p.clone();c.y+=1.01;
     const touched=line.closestPointToPoint(c,true,v);
     if(!p.away&&touched.distanceTo(c)<(q.id==='pilot'?1.67:q.id==='shell'?1.02:1.32)&&touched.distanceToSquared(start)<limit){
       first=v.clone();house=null;hit=true
     }
   }
   if(first&&q.id==='shell'&&!house)house=s.area.houses?.find(b=>b.distanceToPoint(first)<.7);
   return first?{first,house,hit}:null
 }
 function steer(i,d,boost){
   if(pilots[i]){pilots[i].goal.copy(d);pilots[i].speed=clamp(boost,-1,1)}
   if(stations[i]>=0)helm(i,d)
 }
 function moveShot(q,dt){
   q.t+=dt;
   if(q.id==='pilot'){
     q.d.lerp(q.goal,1-Math.exp(-9*dt)).normalize();q.v=12+(q.speed||0)*7
   }
   let velocity=q.d.clone().multiplyScalar(q.v);
   if(q.id==='shell'){
     velocity.y-=11*dt;q.v=velocity.length();q.d.copy(velocity).normalize()
   }
   const end=q.p.clone().addScaledVector(velocity,dt);
   if(!guest()){
     const touch=collision(q,end);
     if(touch||q.t>({pilot:9,shell:7,exile:1.7})[q.id]){
       impact(q,touch?.first||end,touch?.house,touch?.hit);return
     }
   }
   q.p.copy(end);q.body.draw(q.p,q.d,s.t)
 }
 function input(){
   const k=s.keys;
   const v=Number(k.has('KeyW')||k.has('ArrowUp'))-Number(k.has('KeyS')||k.has('ArrowDown'))+(s.pref.stickY?1:-1)*s.joy[1];
   return clamp(v,-1,1)
 }
 function tick(dt){
   const i=local();
   effects.update(dt);
   if(chase?.hold&&(chase.delay-=dt)<0)chase=null;
   if(paused)return;
   if(pilots[i]||stations[i]>=0){
     const k=s.keys,h=Number(k.has('KeyD')||k.has('ArrowRight'))-Number(k.has('KeyA')||k.has('ArrowLeft'))+(s.pref.stickX?-1:1)*s.joy[0];
     s.yaw+=h*dt*1.75;
     s.pitch=clamp(s.pitch+(stations[i]>=0?input():s.rise-s.drop+Number(k.has('KeyE')||k.has('Space'))-Number(k.has('KeyQ')||k.has('ControlLeft')))*dt*1.12,stations[i]>=0?-.92:-1.38,stations[i]>=0?.85:1.38);
     steer(i,dir(s.yaw,s.pitch),input())
   }
   for(let j=0;j<2;j++){
     loads[j]=Math.max(0,loads[j]-dt);
     if(stations[j]>=0)guns()[stations[j]]?.aim(...targets[j],Math.max(0,(loads[j]-1.66)/.44)**2);
     if(riders[j]){
       const p=me(j);
       riders[j].draw(p.p,dir(p.yaw,0),s.t)
     }
   }
   for(const q of shots.values())moveShot(q,dt);
   if(s.duel.online&&(stream+=dt)>.065){
     stream=0;
     if(guest()&&(pilots[i]||stations[i]>=0))send({k:'steer',d:dir(s.yaw,s.pitch).toArray(),speed:input()});
     if(!guest()){
       for(const q of pilots)if(q)send({k:'track',uid:q.uid,p:q.p.toArray(),d:q.d.toArray(),v:q.v});
       for(let j=0;j<2;j++)if(stations[j]>=0)send({k:'aimGun',i:j,d:dir(...targets[j]).toArray()})
     }
   }
   near=-1;
   if(guns().length&&stations[i]<0&&!pilots[i]&&!riders[i]){
     let dist=4.45;
     guns().forEach((g,j)=>{let d=s.pos.distanceTo(g.pos);if(d<dist&&stations[1-i]!==j){near=j;dist=d}})
   }
   refresh()
 }
 function refresh(){
   const i=local(),gun=stations[i]>=0,flight=pilots[i];
   const shown=!!(gun||flight||riders[i]||near>=0);
   buttons.hidden=!shown||s.duel?.locked||paused;stop.hidden=!gun;
   follow.hidden=!gun;if(gun)follow.textContent=s.pref.followShot===false?'开启跟拍':'关闭跟拍';
   const hud=$('hud');hud.classList.toggle('driving',!!flight||gun);hud.classList.toggle('atGun',gun);
   const label=gun?loads[i]>0?'装填 '+loads[i].toFixed(1):'开炮':flight?'引爆水龙':riders[i]?'下龙':'操作火炮';
   if(action.textContent!==label)action.textContent=label;
   action.disabled=gun&&loads[i]>0;
   caption.textContent=flight?'御龙 '+Math.max(0,9-flight.t).toFixed(1)+' s':'';
   caption.hidden=!flight
 }
 function camera(cam){
   const i=local(),pilot=pilots[i],gun=guns()[stations[i]];
   if(!pilot&&!gun)return false;
   const d=dir(s.yaw,s.pitch);
   if(gun){
     if(chase&&chase.shot.t>.13){
       const q=chase.shot;
       if(Math.abs(Math.atan2(Math.sin(s.yaw-Math.atan2(q.d.x,-q.d.z)),Math.cos(s.yaw-Math.atan2(q.d.x,-q.d.z))))>.24)chase=null;
       else{
         const center=chase.hold||q.p;
         cam.position.copy(center).addScaledVector(q.d,chase.hold?-16:-7);
         cam.position.y+=chase.hold?6.5:2.5;
         cam.lookAt(center);cam.updateMatrixWorld();a.hero.visible=false;return true
       }
     }
     cam.position.copy(gun.pos);cam.position.y+=3.38;
     cam.position.addScaledVector(d,-.95);a.hero.visible=false
   }else{
     cam.position.copy(pilot.p).addScaledVector(d,-6.6);cam.position.y+=2.13;
     cam.position.addScaledVector(new V(Math.cos(s.yaw),0,Math.sin(s.yaw)),1.61)
   }
   cam.rotation.set(s.pitch-(pilot?.119:.028),-s.yaw,0,'YXZ');cam.updateMatrixWorld();return true
 }
 function receive(m){
   if(!guest()){
     if(m.k==='operate'&&vec(m.d)&&typeof m.op==='string'&&Number.isInteger(m.index))operate(1,m.op,m.index,new V(...m.d).normalize());
     if(m.k==='steer'&&vec(m.d)&&finite(m.speed))steer(1,new V(...m.d).normalize(),m.speed);
     return
   }
   if(m.k==='burst'&&shots.has(m.uid)&&vec(m.p))burst(shots.get(m.uid),new V(...m.p),vec(m.roof)?new V(...m.roof):null,clamp(finite(m.size)?m.size:1,1,2));
   if(m.k==='track'&&shots.has(m.uid)&&vec(m.p)&&vec(m.d)&&finite(m.v)){
     const q=shots.get(m.uid);
     q.p.lerp(new V(...m.p),.67);q.d.fromArray(m.d).normalize();
     if(q.i!==local()){q.goal.copy(q.d);q.speed=(m.v-12)/7}
   }
   if(m.i!==0&&m.i!==1)return;
   if(m.k==='cut')cut(m.i);
   if(m.k==='gun'&&Number.isInteger(m.index))station(m.i,m.index);
   if(m.k==='aimGun'&&m.i!==local()&&vec(m.d))helm(m.i,new V(...m.d).normalize());
   if(m.k==='ride')ride(m.i,m.on===true);
   if(m.k==='launch'&&shots.size<24&&['pilot','exile','shell'].includes(m.id)&&Number.isInteger(m.uid)&&!shots.has(m.uid)&&vec(m.p)&&vec(m.d))spawn(m.i,m.id,new V(...m.p),new V(...m.d),m.uid)
 }
 function clear(){
   for(const q of shots.values())remove(q);
   for(let i=0;i<2;i++){ride(i,false);station(i,-1);loads[i]=0}
   effects.clear();chase=null;near=-1;paused=false;refresh()
 }
 return {tick,clear,start,interact,exit,receive,camera,pilots,riders,stations,shots,
   hold(i){return !!pilots[i]||stations[i]>=0},
   get riding(){return !!riders[local()]},get driving(){return !!pilots[local()]||stations[local()]>=0},
   stop(){clear();paused=true;refresh()},
   cancel(i){cut(i);if(!guest())send({k:'cut',i})},
   get near(){return near}
 }
};
