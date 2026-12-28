// The host simulates both combatants. Clients submit movement and cast intent.
// HP, displacement, debuffs, round time and the outcome all come from the host.
window.kazeDuel=function(s,a){
 const version=22;
 const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
 const T=THREE,V=T.Vector3,$=id=>document.getElementById(id),lan=window.KazeLAN,magic=s.spells;
 const hud=$('battleHud'),signal=$('signal'),aim=$('aim'),tag=$('enemyTag');
 const D={get local(){return side},active:false,waiting:false,online:false,locked:false,players:[],speed:()=>self()?.slow>0?1.82:3.8};
 const arenas={steps:[0,0,-30,0,14],garden:[8,0,26,0,12],lake:[0,0,29.6,90,13],city:[0,24.134,0,90,13],town:[0,0,7.64,90,12],coast:[32,.92,-20.36,90,11]};
 const stage=new T.Group();a.scene.add(stage);stage.visible=false;
 const ring=new T.Mesh(new T.RingGeometry(.48,.55,48),new T.MeshBasicMaterial({color:0xff5736,side:T.DoubleSide}));
 ring.rotation.x=-Math.PI/2;ring.position.y=.07;stage.add(ring);
 let avatar,mixer,loading,acts={},status='',address='',code='',side=0,serial=0,readyTimer,prev=null;
 let players=[],pending=[],turn=0,round=0,acc=0,count=0,remaining=0,ended=false,ai=0,botStep=0,combo=0;
 const self=()=>players[side],other=()=>players[1-side];
 const finite=n=>Number.isFinite(n)&&Math.abs(n)<50000,vec=v=>Array.isArray(v)&&v.length===3&&v.every(finite);
 const send=m=>{if(D.online)lan.send(JSON.stringify({...m,r:round}))};
 const point=(p,q)=>Math.atan2(q.x-p.x,p.z-q.z);
 const paint=()=>{if(s.menu==='mode')panel($('content'))};
 async function rival(){
   if(!loading)loading=new GLTFLoader().loadAsync(window.localAssets?.models.LOD1||'A77_LOD1.glb').then(m=>{
     avatar=m.scene;stage.add(avatar);mixer=new T.AnimationMixer(avatar);
     avatar.traverse(o=>{if(o.isMesh){o.frustumCulled=false;o.material.color.setHex(0xffb7c9)}});
     for(const clip of m.animations){let act=mixer.clipAction(clip);acts[clip.name]=act;act.play();act.weight=clip.name==='Idle'?1:0}
   });
   await loading
 }
 function leave(reason=''){
   serial++;clearTimeout(readyTimer);if(D.online)lan.close();
   D.active=D.waiting=D.online=D.locked=false;ended=false;address=code=status='';side=0;
   stage.visible=false;hud.hidden=aim.hidden=signal.hidden=tag.hidden=true;pending=[];players=D.players=[];
   a.ui.close();magic.reset();$('pace').hidden=false;
   if(s.ready)s.name=s.spots[s.place]?.[0]||s.spots[0][0];
   if(prev&&s.ready&&s.id===prev.map)a.place(prev.p,prev.yaw,prev.fly);
   else if(s.ready)a.ui.refresh();
   prev=null;
   if(reason)a.ui.hint(reason,3500)
 }
 function panel(el){
   const button=(id,label,secondary=false)=>'<button id="'+id+'" class="'+(secondary?'minorBtn':'mainBtn')+'">'+label+'</button>';
   let v='';
   if(D.waiting){
     v='<h3 id="roomStatus"></h3>'+(address?'<div class="pair">房主地址 <b id="roomAddr"></b>　配对码 <b id="roomCode"></b></div><p>另一台安卓设备连接同一 Wi-Fi，在「加入房间」里填入这两项。</p>':'')+button('exitMatch','取消连接',true);
   }else if(D.active){
     const won=self().hp-other().hp;
     v='<h3>'+(ended?won>0?'胜利':won<0?'惜败':'平局':D.online?'局域网对战进行中':'单人对练已暂停')+'　·　'+self().hp+' / '+other().hp+'</h3>';
     if(!ended)v+=button('resumeMatch','继续战斗');
     if(!side)v+=button('again',ended?'再战一局':'重新开始',!ended);
     else v+='<p>由房主开始下一局</p>';
     v+=button('exitMatch','退出对战，返回漫游',true);
   }else{
     v='<div class="modeGrid"><article><small>01　/　SOLO</small><h3>'+s.cfg[s.id][0]+'</h3><p>自由探索或与魔法师对练。可先在地图中选择战场。</p>'+button('solo','开始单人对练')+button('free','自由漫游',true)+'</article>'+
     '<article><small>02　/　LOCAL</small><h3>局域网双人对战</h3>'+
     (lan?'<p>两台安卓设备需连接同一可信 Wi-Fi。房主决定地图与天气。</p>'+button('hostRoom','创建房间')+'<div class="join"><input id="hostIp" aria-label="房主地址" placeholder="房主 IPv4 地址" maxlength="15" inputmode="decimal"><input id="pairCode" placeholder="六位配对码" aria-label="配对码" inputmode="numeric" maxlength="6">'+button('joinRoom','加入房间',true)+'</div><output id="joinError"></output>':'<p>请在两台安卓设备上安装同一版 APK。电脑版支持自由漫游和单人对练。</p>')+'</article></div>';
   }
   el.innerHTML='<div class="modeContent">'+v+'<p class="fine">每局 120 秒，生命归零或时间耗尽时结算。将对手保持在准星附近，可飞行、闪避或切换技能组。时间到时生命较多的一方获胜。</p></div>';
   if($('roomStatus'))$('roomStatus').textContent=status;
   if($('roomAddr')){$('roomAddr').textContent=address;$('roomCode').textContent=code}
   const on=(id,fn)=>{if($(id))$(id).onclick=fn};
   on('solo',()=>prepare('bot'));on('free',a.ui.close);on('exitMatch',()=>leave('已返回自由模式'));
   on('resumeMatch',a.ui.close);on('again',()=>{if(!side){round++;send({k:'start'});begin()}});
   on('hostRoom',()=>prepare('host'));on('joinRoom',()=>{
     let ip=$('hostIp').value.trim(),pin=$('pairCode').value.trim();
     if(!/^\d{1,3}(\.\d{1,3}){3}$/.test(ip)||!/^\d{6}$/.test(pin)){$('joinError').textContent='请检查地址与六位配对码';return}
     prepare('client',ip,pin)
   })
 }
 async function prepare(role,ip,pin){
   if(D.active||D.waiting)return;
   const token=++serial;
   prev={p:s.pos.clone(),yaw:s.yaw,map:s.id,fly:s.flying};
   side=+(role==='client');D.waiting=D.locked=true;D.online=role!=='bot';status='正在准备对战…';round=0;paint();
   try{
     await rival();if(token!==serial)return;
     if(!D.online){round++;begin();return}
     status=side?'正在连接房主…':'正在创建房间…';paint();
     if(side)lan.join(ip,pin);else lan.host()
   }catch{loading=null;leave('无法准备对战，请重新进入')}
 }
 function begin(){
   clearTimeout(readyTimer);D.active=true;D.waiting=false;D.locked=true;ended=false;pending=[];magic.reset();a.ui.close();a.ui.clean(false);
   let [x,y,z,angle,gap]=s.area.arena||arenas[s.id],theta=angle*Math.PI/180;
   players=D.players=[0,1].map(i=>{
     const p=new V(x,y,z).addScaledVector(new V(Math.sin(theta),0,-Math.cos(theta)),(i-.5)*gap);
     p.y=a.support(p.x,p.z,y).floor;
     return {p,yaw:theta+i*Math.PI,fly:false,hp:100,shield:0,slow:0,away:0,cd:{},next:0,seq:0,anchor:null}
   });
   a.place(self().p,self().yaw,false);stage.position.copy(other().p);
   s.name=D.online?'局域网对战':'单人对练';a.ui.refresh();
   turn=acc=combo=botStep=0;count=3;remaining=120;ai=1.34;hud.hidden=aim.hidden=false;$('pace').hidden=true;
   hud.innerHTML='<div>我方 <b id="ownHp">100</b><meter min="0" max="100" id="ownBar"></meter></div><strong id="timer"></strong><div>'+(D.online?'对手':'陪练')+' <b id="foeHp">100</b><meter min="0" max="100" id="foeBar"></meter></div>';
   display()
 }
 function warp(i,pos,yaw,fly){
   const p=players[i];p.p.copy(pos);p.yaw=yaw;p.fly=fly;p.seq++;
   if(i===side)a.place(pos,yaw,fly);else stage.position.copy(pos);
   a.fx.cast('portal',pos);
   send({k:'warp',i,pos:pos.toArray(),yaw,fly,seq:p.seq})
 }
 function exile(i){
   const p=players[i],choices=s.spots.filter(r=>players.every(v=>Math.hypot(r[1]-v.p.x,r[2]-v.p.z)>15)&&Math.abs((r[5]||0)-p.p.y)<42&&Math.hypot(r[1]-p.p.x,r[2]-p.p.z)<83);
   s.riders.cancel(i);
   let [name,x,z,angle,,y,fly]=(choices.length?choices:s.spots)[Math.floor(Math.random()*(choices.length||s.spots.length))];
   let pos=new V(x,y??s.area.ground(x,z,0),z);
   for(let j=0;j<14;j++){
     let u=x+Math.random()*5-2.5,w=z+Math.random()*5-2.5,b=a.support(u,w,pos.y);
     if(!b.wall&&(fly||Math.abs(b.floor-pos.y)<1)){pos.set(u,fly?pos.y:b.floor,w);break}
   }
   if(!choices.length){
     for(let t=0;t<40;t++){
       const phi=Math.random()*Math.PI*2,l=23+Math.random()*22;
       pos.copy(p.p);pos.x+=l*Math.cos(phi);pos.z+=l*Math.sin(phi);
       const b=a.support(pos.x,pos.z,p.p.y);
       if(b.wall||pos.distanceTo(players[1-i].p)<15||Math.abs(b.floor-p.p.y)>10)continue;
       pos.y=b.floor;fly=false;break
     }
     if(a.support(pos.x,pos.z,pos.y).wall||Math.abs(s.area.ground(pos.x,pos.z,pos.y)-pos.y)>13){
       pos.copy(p.p);pos.y+=14+Math.random()*9;fly=true
     }
   }
   p.away=.7;warp(i,pos,point(pos,players[1-i].p),!!fly)
 }
 function harm(i,amount,kind){
   const victim=players[i];
   if(!victim||ended||victim.away>0||victim.shield>0)return;
   victim.hp=Math.max(0,victim.hp-amount);a.fx.cast('hit',victim.p);send({k:'hit',i});
   if(kind==='ice')victim.slow=3;
   if(kind==='exile'&&victim.hp>0)exile(i)
 }
 function launch(i,id,d){
   if(!D.active||ended||count>0||side||!magic.valid(id)||!Number.isFinite(d.lengthSq())||d.lengthSq()<.5)return false;
   const p=players[i],enemy=players[1-i],m=magic.info[id];
   if(p.away>0||p.next>turn||p.cd[id]>turn||s.riders.hold(i))return false;
   if(s.riders.riders[i]&&['ride','portal','blink'].includes(id))return false;
   p.cd[id]=turn+m.cd;p.next=turn+.32;d.normalize();
   const target=enemy.p.clone().sub(p.p),dist=target.length();
   if(id!=='pilot'&&m.dmg&&target.clone().normalize().dot(d)>.955)d.copy(target).normalize();
   if(['pilot','ride','exile'].includes(id)){s.riders.start(i,id,p.p,d);return true}
   magic.show(id,p.p,d);send({k:'fx',id,i,p:p.p.toArray(),d:d.toArray()});
   if(id==='shield')p.shield=2.5;
   else if(id==='heal')p.hp=Math.min(100,p.hp+24);
   else if(id==='portal'){
     if(!p.anchor){p.anchor={pos:p.p.clone(),yaw:p.yaw,fly:p.fly};p.rune=a.fx.cast(id,p.p,d,true);if(i===side)a.ui.hint('已标记回归阵')}
     else{const b=p.anchor;p.anchor=null;p.rune?.();warp(i,b.pos,b.yaw,b.fly)}
   }else if(id==='blink')warp(i,magic.blink(p.p,d,p.fly),p.yaw,p.fly);
   else if(enemy.away<=0&&dist<=m.range+4){
     pending.push({i,id,d,o:p.p.clone(),t:0})
   }
   return true
 }
 function cast(id,d){
   if(!D.active||D.locked||self().away>0||self().next>turn)return false;
   if(!side)return launch(0,id,d);
   self().next=turn+.34;send({k:'cast',id,d:d.toArray()});return true
 }
 function hit(dt){
   for(let j=pending.length-1;j>=0;j--){
     let q=pending[j],m=magic.info[q.id],i=1-q.i,victim=players[i],b= q.t*m.speed;
     q.t+=dt;let e=q.t*m.speed;
     const diff=victim.p.clone().sub(q.o),z=diff.dot(q.d),r=m.radius;
     const between=z>=b-1.25&&z<=e+1.25&&z<=m.range;
     const cross=diff.addScaledVector(q.d,-z);
     const touched=between&&(q.id==='tsunami'?Math.hypot(cross.x,cross.z)<r&&cross.y>=-1.6&&cross.y<7:cross.length()<r);
     if(!touched&&e<m.range)continue;
     pending.splice(j,1);
     if(!touched||victim.away>0||victim.shield>0)continue;
     harm(i,m.dmg,q.id);
     if(victim.hp<=0)break
   }
 }
 function bot(dt){
   const p=players[1];if(p.away>0||self().away>0)return;
   let d=self().p.clone().sub(p.p),l=d.length();d.normalize();p.yaw=point(p.p,self().p);
   const pace=(p.slow>0?.52:1)*dt,strafe=Math.sin(turn*1.9)*(l>24?.52:1.53);
   const air=self().fly||Math.abs(self().p.y-p.p.y)>2.25||l>18||turn%14>8;
   let forward=l>13?Math.min(15,3.2+(l-13)*.46):l<6?-2.85:0;
   let x=p.p.x+pace*(d.x*forward-d.z*strafe),z=p.p.z+pace*(d.z*forward+d.x*strafe);
   const b=a.support(x,z,p.p.y),below=a.support(p.p.x,p.p.z,p.p.y);
   const blocked=b.wall||Math.abs(p.p.y-b.floor)>1.12&&!p.fly;
   const goal=blocked?p.p.y+3.5:air?Math.max(b.floor+1.75,self().p.y+1.6+Math.sin(turn*1.77)*1.14):b.floor;
   const climb=clamp(goal-p.p.y,-pace*7.8,pace*(l>26?11.5:5.7));
   if(!blocked){p.p.x=x;p.p.z=z}
   p.p.y=Math.min(below.ceiling-1.58,Math.max((blocked?below:b).floor,p.p.y+climb));
   p.fly=p.p.y-(blocked?below:b).floor>.15;
   if(l>40)ai=Math.max(ai,.45);
   if((ai-=dt)<=0){
     const plan=['water','fire','ice','storm','tsunami','shield','dragon','exile','heal','meteor'];
     launch(1,plan[combo++%plan.length],d);ai=1.8+Math.random()*1.15
   }
 }
 function display(){
   const me=self(),rival=other(),dist=me.p.distanceTo(rival.p);
   stage.visible=!ended&&!me.away&&!rival.away;
   aim.hidden=!stage.visible;
   tag.hidden=!stage.visible;
   if(stage.visible){
     const p=stage.position.clone();p.y+=2.26;p.project(a.cam);
     const front=p.z<1&&p.z>=-1&&Math.abs(p.x)<.92&&Math.abs(p.y)<.88;
     const angle=point(me.p,rival.p)-s.yaw;
     tag.style.left=(front?50+p.x*50:Math.sin(angle)>0?93:7)+'%';
     tag.style.top=(front?50-p.y*50:45)+'%';
     tag.textContent=(front?'':Math.sin(angle)>0?'▶ ':'◀ ')+(rival.shield>0?'护盾 ':'')+Math.round(dist)+' m'
   }
   for(const [v,id]of [[me,'own'],[rival,'foe']]){
     $(id+'Hp').textContent=v.hp;$(id+'Bar').value=v.hp
   }
   $('timer').textContent=Math.ceil(remaining)+'s';
   signal.textContent=count>0?Math.ceil(count):me.away>0?'异域转移':rival.away>0?'对手已被转移 · '+Math.ceil(rival.away):me.shield>0?'结界保护':me.slow>0?'霜冻减速':'';
   signal.hidden=ended||!signal.textContent
 }
 function finish(){
   ended=true;D.locked=true;s.riders.stop();display();a.ui.open('mode')
 }
 function snapshot(){
   send({k:'state',count,remaining,ended,actors:players.map(p=>({p:p.p.toArray(),yaw:p.yaw,fly:p.fly,hp:p.hp,shield:p.shield,away:p.away,slow:p.slow,seq:p.seq}))})
 }
 function tick(dt){
   if(!D.active||ended){s.riders.tick(dt);return}
   const me=self(),foe=other();
   me.p.copy(s.pos);me.yaw=s.yaw;me.fly=s.flying;
   s.riders.tick(dt);acc+=dt;
   if(count>0){if(!side)count=Math.max(0,count-dt)}
   else{
     turn+=dt;
     if(!side){
       remaining=Math.max(0,remaining-dt);
       players.forEach((p,i)=>{
         p.shield=Math.max(0,p.shield-dt);p.slow=Math.max(0,p.slow-dt);
         p.away=Math.max(0,p.away-dt)
       });
       if(!D.online)bot(dt);hit(dt);
       if(remaining<=0||players.some(p=>p.hp<=0)){finish();if(D.online)snapshot();return}
     }
   }
   D.locked=count>0||me.away>0;
   if(D.online&&acc>=.066){
     if(!side)snapshot();
     else send({k:'move',p:me.p.toArray(),yaw:me.yaw,fly:me.fly,seq:me.seq});
     acc=0
   }
   const moving=stage.position.distanceToSquared(foe.p)>.0009;
   stage.position.lerp(foe.p,1-Math.exp(-17*dt));stage.rotation.y=Math.PI-foe.yaw;
   for(const [name,act]of Object.entries(acts))act.weight+=((name===(foe.fly?'Flight':moving?'Run':'Idle')?1:0)-act.weight)*Math.min(1,dt*13);
   mixer?.update(dt);display()
 }
 async function receive(m){
   if(!m||typeof m.k!=='string'||!Number.isSafeInteger(m.r)||!D.online)return;
   if(m.k==='world'&&side&&D.waiting&&m.r===0&&serial>0){
     if(m.ver!==version||!Object.hasOwn(s.cfg,m.id)||!['spring','summer','night','dusk','rain'].includes(m.weather))return leave('联机版本不匹配');
     const token=serial;
     if(!s.ready)return;
     status='正在同步地图…';paint();
     if(s.id!==m.id&&!await a.travel(m.id))return leave('地图加载失败');
     if(token!==serial)return;
     a.setWeather(m.weather);send({k:'ready',ver:version});return
   }
   if(m.k==='ready'&&!side&&D.waiting&&m.r===0){if(m.ver!==version)return leave('双方请使用相同版本');round=1;send({k:'start'});begin();return}
   if(m.k==='start'&&side&&m.r===round+1&&s.ready){round=m.r;begin();return}
   if(!D.active||ended||m.r!==round)return;
   s.riders.receive(m);
   if(!side){
     if(m.k==='cast'&&vec(m.d)&&magic.valid(m.id))launch(1,m.id,new V(...m.d));
     if(m.k==='move'&&vec(m.p)&&finite(m.yaw)&&m.seq===other().seq&&other().away<=0&&count<=0){
       const p=other(),pos=new V(...m.p);
       // Reject discontinuities while allowing ordinary LAN jitter.
       let allowed=Math.min(14,(s.riders.riders[1]?3.8:1.4)+Math.max(0,turn-botStep)*(s.riders.riders[1]?15:8));
       if(p.p.distanceTo(pos)>allowed){warp(1,p.p,p.yaw,p.fly);return}
       botStep=turn;p.p.copy(pos);p.yaw=m.yaw;p.fly=!!m.fly
     }
     return
   }
   if(m.k==='fx'&&magic.valid(m.id)&&vec(m.p)&&vec(m.d)){
     const pos=new V(...m.p),direction=new V(...m.d).normalize();
     magic.show(m.id,pos,direction);
     if(m.id==='portal'&&(m.i===0||m.i===1)){
       let p=players[m.i];
       if(p.rune){p.rune();p.rune=null}
       else{p.rune=a.fx.cast('portal',pos,direction,true);if(m.i===side)a.ui.hint('已标记回归阵')}
     }
   }
   if((m.i===0||m.i===1)&&m.k==='hit')a.fx.cast('hit',players[m.i].p);
   if((m.i===0||m.i===1)&&m.k==='warp'&&vec(m.pos)&&finite(m.yaw)&&Number.isInteger(m.seq)){
     const p=players[m.i];p.p.fromArray(m.pos);p.seq=m.seq;
     if(m.i===side)a.place(p.p,m.yaw,!!m.fly);else stage.position.copy(p.p);
     a.fx.cast('portal',p.p)
   }
   if(m.k==='state'&&Array.isArray(m.actors)&&m.actors.length===2&&finite(m.count)&&finite(m.remaining)){
     if(!m.actors.every(p=>p&&vec(p.p)&&[p.yaw,p.hp,p.away,p.slow,p.shield,p.seq].every(finite)))return;
     count=m.count;remaining=m.remaining;
     m.actors.forEach((data,i)=>{
       const p=players[i];
       for(const key of ['hp','away','slow','shield'])p[key]=data[key];
       if(i!==side){p.p.fromArray(data.p);p.yaw=data.yaw;p.fly=!!data.fly}
     });
     if(m.ended===true)finish()
   }
 }
 addEventListener('kaze:lan',e=>{
   if(!D.online)return;
   const m=e.detail;
   if(m.type==='closed')return leave(m.reason||'已断开局域网连接');
   if(m.type==='hosting'){address=m.ip;code=m.code;status='等待另一位玩家';paint()}
   if(m.type==='connected'){
     status='正在等待双方加载地图…';paint();
     readyTimer=setTimeout(()=>leave('等待对方加载超时'),60000);
     if(!side)send({k:'world',ver:version,id:s.id,weather:s.weather})
   }
   if(m.type==='message'){
     let packet;try{packet=JSON.parse(m.data)}catch{return}
     receive(packet).catch(()=>leave('联机同步中断'))
   }
 });
 return Object.assign(D,{tick,panel,leave,cast,send,harm})
};
