window.interfaceFor=(s,a)=>{
const $=id=>document.getElementById(id),$$=q=>[...document.querySelectorAll(q)],clamp=(x,l,h)=>Math.max(l,Math.min(h,x)),D=Math.PI/180;
const icons={
 book:'M12 6C9 3 4 3 2 4v15c3-1 7-1 10 2 3-3 7-3 10-2V4c-3-1-7-1-10 2v15 M5 8l4 1m-4 3 4 1m6-4 4-1m-4 5 4-1',
 duel:'M3 3l5 1 11 12-3 3L4 8z M13 19l6-6m-2 4 4 4M3 21l8-9m-6 1 6 6m2-11 4-4 4-1-1 5-4 4',
 eye:'M3 20V4h18v16z M8 9a2 2 0 1 0 4 0a2 2 0 1 0 -4 0 M5 18c1-6 9-6 10 0m1-12v3m2-1.5h-4',
 focus:'M4 9V5h5m6 0h5v4m0 6v4h-5m-6 0H4v-4 M7 12q5-7 10 0q-5 7-10 0 M12 11v2',
 settings:'M4 6h4m4 0h8M4 12h10m4 0h2M4 18h2m4 0h10 M8 6a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M14 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M6 18a2 2 0 1 0 4 0a2 2 0 1 0-4 0',
 wing:'M11 20L8 9 2 5q1 7 5 8H4q2 3 5 3m4 4 3-11 6-4q-1 7-5 8h3q-2 3-5 3M12 4v7m-2-5 2-2 2 2',
 speed:'M3 16l5-5-5-5m6 10 5-5-5-5m6 10 5-5-5-5',
 storm:'M13 1 4 14h7L9 23l11-14h-7L16 1l-3 0Z M4 8l2-3m12 13-2 3',
 water:'M14 2C8 10 2 11 5 18c2 5 12 5 14-1 2-5-5-8-5-15ZM8 16q0 3 4 3M3 13q7-4 12 0t7-2',
 fire:'M9 22C-2 16 9 10 7 6q3 1 3 4 5-4 2-9c7 4 7 9 5 12l3-3q3 9-6 12 3-6-2-9 1 4-2 5-1-2-2-2-1 3 1 6Z',
 dragon:'M3 6q4 1 7-1L9 2l6 3 4-2-1 4 4 3-4 2-3-2q-6 1-5 5t6 1q-4 1-4-2 0-2 4-1c7 2 3 9-3 9C4 22 1 14 7 9L2 10l4-2ZM14.6 7.3l1.3.4M9 11Q2 12 2 17m5-4q-2 4-1 6m11-8q3 3 6 1',
 up:'M5 13l7-7 7 7m-14 5 7-7 7 7',down:'M5 6l7 7 7-7m-14 5 7 7 7-7',x:'M5 5l14 14M5 19 19 5',
 sun:'M7 12a5 5 0 1 0 10 0 5 5 0 1 0-10 0M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2',
 gps:'M12 21Q-1 8 9 4q3-2 6 0 10 4-3 17ZM10 10a2 2 0 1 0 4 0 2 2 0 1 0-4 0'};
const svg=(id)=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="'+(id==='dragon'?1.13:1.59)+'" stroke-linejoin="round" stroke-linecap="round"><path d="'+icons[id]+'"/></svg>';
for(let el of $$('[data-icon]'))el.innerHTML=svg(el.dataset.icon);
const keys=kazeKeys(s,a);
const layout=kazeLayout(s,a,{close,clean,release,open,hint});
const modes={spring:'落樱',summer:'初夏',dusk:'黄昏',night:'星夜',rain:'细雨'};
let timer,activeMap,spawn,contact=new Map(),cx=0,cy=0,jid=null,delayed=null,cur=0;
function hint(text,ms=1850){let el=$('notice');el.textContent=text;el.classList.add('show');clearTimeout(timer);timer=setTimeout(()=>el.classList.remove('show'),ms)}
$('tour').onclick=a.tour;$('flightExit').onclick=a.exitTour;
$('year').onclick=async()=>{
 if(!s.ready||s.menu||s.duel.active||s.duel.waiting)return;
 const [p,yaw,fly,pitch]=[s.pos.clone(),s.yaw,s.flying,s.pitch];
 if(!await a.travel(s.id==='koenji'?'future':'koenji'))return;
 p.y=Math.max(p.y,s.area.ground(p.x,p.z,p.y));
 if(!a.support(p.x,p.z,p.y).wall){a.place(p,yaw,fly);s.pitch=pitch}
 hint(s.cfg[s.id][0])
};
function refresh(){
 $('tour').hidden=!s.area?.flight||!!s.duel?.active||!!s.duel?.waiting;
 $('year').hidden=!['koenji','future'].includes(s.id)||!!s.duel?.active;
 $('year').textContent=s.id==='koenji'?'前往 2126 年':'返回 2026 年';
 $('place').textContent=s.cfg[s.id][0];$('spot').textContent=s.name||'';
 $('weather').innerHTML=svg('sun')+modes[s.weather];
 $('pace').querySelector('strong').textContent=s.pref.speed.toFixed(s.pref.speed===.5?1:s.pref.speed%1?2:1)+'×';
 $('fly').classList.toggle('on',s.flying);$('fly').title=s.flying?'落地':'起飞';$('height').hidden=!s.flying;
 $('view').classList.toggle('on',s.pref.view===1);
 $('view').title=s.pref.view===1?'切换为第三人称':'切换为第一人称';$('view').innerHTML=svg(s.pref.view===1?'focus':'eye')
}
const setStick=(x,z)=>{s.joy=[x,z];$('nub').style.transform='translate('+x*98+'%,'+z*98+'%)'};
function release(){
 keys.release();contact.clear();setStick(0,0);s.rise=s.drop=0;jid=null;$('stick').classList.remove('on')
}
function close(){keys.cancel();$('panel').removeAttribute('data-page');s.menu='';$('sheet').hidden=true;release()}
function clean(v){s.hide=v;$('hud').hidden=v;release();if(!v)layout.resized()}
function open(name){
 if(!s.ready)return;
 if(s.duel?.active&&['atlas','weather'].includes(name)){hint('对战期间由房主同步场景');return}
 if(s.duel?.waiting&&name==='atlas'){hint('请先取消房间');return}
 if(s.hide)clean(false);
 keys.cancel();release();$('panel').dataset.page=name;s.menu=name;$('sheet').hidden=false;
 $('heading').textContent=({mode:'游戏模式',book:'魔法书',atlas:'选择地图',settings:'漫游设置',weather:'季节与天气'})[name];
 $('minor').textContent='風見町　/　'+({mode:'DUEL',book:'GRIMOIRE',atlas:'ATLAS',settings:'OPTIONS',weather:'SKY'})[name];
 let el=$('content');el.scrollTop=0;
 if(name==='mode'){s.duel.panel(el);return}
 if(name==='book'){s.spells.panel(el);return}
 if(name==='atlas'){
   activeMap=s.id;
   el.innerHTML='<div class="atlasTabs"><button data-start="0">风见町</button><button data-start="6">希干希纳区</button><button data-start="10">艾恩葛朗特</button><button data-start="14">东京访景</button><button data-start="17">潮汐之上</button></div><div class="cards">'+Object.entries(s.cfg).map(([id,[title,sub]],i)=>'<button class="card" data-zone="'+id+'" style="background-image:linear-gradient(0deg,#061e38d9,transparent 72%),url(places/'+id+'.jpg)"><em>'+String(i+1).padStart(2,'0')+'</em><span><b>'+title+'</b><small>'+sub+'</small></span></button>').join('')+'</div><div class="routes" id="stops"></div>';
   function select(id){
    activeMap=id;for(let btn of $$('.card'))btn.classList.toggle('chosen',btn.dataset.zone===id);
    let t=$('stops');
    if(id===s.id){
     t.innerHTML='<div class="caption">地图内传送</div><div class="jump">'+s.spots.map((row,i)=>'<button data-go="'+i+'">'+svg('gps')+row[0]+'</button>').join('')+'</div>';
     for(let btn of $$('[data-go]'))btn.onclick=()=>a.go(+btn.dataset.go)
    }else{
     t.innerHTML='<div class="caption">目的地　'+s.cfg[id][0]+'</div><button class="confirm">前往探索　↗</button>';
     t.querySelector('button').onclick=()=>a.travel(activeMap)
    }
   }
   for(let btn of $$('.card'))btn.onclick=()=>{let m=btn.dataset.zone;if(m===activeMap&&m!==s.id)a.travel(m);else select(m)};
   function groupFor(i){return i<6?0:i<10?6:i<14?10:i<17?14:17}
   function showRegion(n){
     el.querySelector('.cards').classList.toggle('fourMaps',n===6||n===10);
     const filtered=Object.keys(s.cfg).filter((id,i)=>groupFor(i)===n);
     for(let b of $$('[data-start]'))b.classList.toggle('current',+b.dataset.start===n);
     for(let b of $$('.card'))b.hidden=!filtered.includes(b.dataset.zone);
     select(filtered.includes(s.id)?s.id:filtered[0]);el.scrollTop=0
   }
   for(let b of $$('[data-start]'))b.onclick=()=>showRegion(+b.dataset.start);
   showRegion(groupFor(Object.keys(s.cfg).indexOf(s.id)))
 }else if(name==='weather'){
  el.innerHTML='<div class="skies">'+Object.entries(modes).map(([id,title])=>'<button class="'+id+' '+(id===s.weather?'active':'')+'" data-climate="'+id+'"><i></i><b>'+title+'</b></button>').join('')+'</div>';
  for(let b of $$('[data-climate]'))b.onclick=()=>{a.setWeather(b.dataset.climate);close();hint(modes[s.weather])}
 }else{
  function group(label,key,opts){return '<div class="set"><b>'+label+'</b><div>'+opts.map(([val,n])=>'<button data-pref="'+key+'" data-val="'+val+'" class="'+(s.pref[key]===val?'active':'')+'">'+n+'</button>').join('')+'</div></div>'}
  el.innerHTML='<nav id="configTabs"><button data-tab="general">常规</button><button data-tab="directions">方向</button><button data-tab="keys">键盘改键</button><button id="editLayout">触屏布局</button></nav><div id="configBody"></div>';
  const body=$('configBody');
  function tab(id){
   keys.cancel();el.scrollTop=0;
   for(let b of $$('[data-tab]'))b.classList.toggle('active',b.dataset.tab===id);
   if(id==='keys'){keys.render(body);return}
   if(id==='credits'){
     body.innerHTML='<div class="guide"><h3>来源与致谢</h3><p>感谢 2youg1 的《青時雨》项目 github.com/2youg1/ame-garden。庭园使用东京都数字服务局 2023 年测绘数据（09LD1761，CC BY 4.0）及上游处理的地形、树冠分组和屋顶拟合结果。风见町重新制作了凉亭、植物、水面和交互。源码中没有引入其 GPL 渲染器。</p><p>感谢 Norio Shimizu 的 Kōenji Station 项目 github.com/norio/tokyo-platform。2026 和 2126 场景经移动端转换，保留原作者 MIT 声明。Copyright © 2026 norio。感谢 Poly Haven 的材质，以及 Shellparakeet 与 Douglas Perkins 的 CC0 照片。</p><p>风见町开发署名为 aib-abc · gpt6.3astra。角色、场景和第三方作品权利归各自权利人，完整引用与许可见 github.com/aib-abc/kazemachi 的 NOTICE.md。测绘数据许可见 creativecommons.org/licenses/by/4.0/。</p></div>';return
    }
    if(id==='guide'){
    body.innerHTML='<div class="guide"><p>摇杆移动，拖动画面环视，双指缩放跟随距离。到「方向」可分别反转镜头和摇杆。到「触屏布局」可拖动按键并缩放，支持左右手互换。</p><p>点羽翼起飞，用箭头控制高度。启用跟随视线时，向上看并前进也可以爬升。再点羽翼降落。</p><p>点右上角魔法书更换技能，底部组名切换技能组。点双剑进入练习或局域网对战。点地名传送，点天气按钮切换天气。点取景框隐藏界面，轻触空白处恢复。</p><p>元素组第 3 槽或御龙组第 3 槽可操控水龙，拖动转向，再点技能可引爆。御龙组第 2 槽可骑乘飞行。到希干希纳区域的城墙炮位，靠近炮车后点操作火炮。异域转移仅在命中对手时生效。</p><p>'+keys.guide()+'</p></div>';return
   }
   const axes=[[false,'正常'],[true,'反转']];
   if(id==='directions'){
     body.innerHTML='<div class="options">'+group('镜头左右','invertX',axes)+group('镜头上下','invertY',axes)+group('摇杆左右','stickX',axes)+group('摇杆前后','stickY',axes)+
     group('飞行方向','flightPitch',[[true,'跟随视线'],[false,'水平飞行']])+
     '<div class="short"><button id="normalAxes">恢复默认</button><button id="oldAxes">使用旧版镜头</button></div><p class="directionNote" id="axisHelp"></p></div>';
     const restore=old=>{Object.assign(s.pref,{invertX:old,invertY:old});if(!old)Object.assign(s.pref,{stickX:false,stickY:false,flightPitch:true});a.save();tab(id)};
     $('normalAxes').onclick=()=>restore(false);$('oldAxes').onclick=()=>restore(true)
   }else{
     const sounds=[[true,'开启'],[false,'静音']];
     body.innerHTML='<div class="options">'+group('移动速度','speed',[[.5,'0.5×'],[1,'1×'],[2,'2×'],[4,'4×'],[8,'8×']])+group('视角','view',[[1,'第一人称'],[3,'第三人称']])+group('镜头距离','radius',[[2.75,'近'],[4.43,'标准'],[5.8,'远']])+group('转向灵敏度','sens',[[.6,'慢'],[1,'标准'],[1.65,'快']])+group('画质','quality',[[0,'流畅'],[1,'均衡'],[2,'精细']])+
       group('环境音','volume',sounds)+group('法术音与炮声','spellVolume',sounds)+
       '<div class="short"><button id="home">回到落脚点</button><button id="manual">操作说明</button><button id="authors">来源与致谢</button></div></div>';
     $('home').onclick=()=>{a.restore();close()};$('manual').onclick=()=>tab('guide');$('authors').onclick=()=>tab('credits')
   }
   function explain(){
    if($('axisHelp'))$('axisHelp').textContent='向右拖会向'+(s.pref.invertX?'左':'右')+'看，向上拖会'+(s.pref.invertY?'低头':'抬头')+'。摇杆方向只影响触屏移动。'
   }
   explain();
   for(let b of $$('[data-pref]'))b.onclick=()=>{
     let key=b.dataset.pref,val=JSON.parse(b.dataset.val);
     for(let btn of $$('[data-pref="'+key+'"]'))btn.classList.toggle('active',btn===b);
     s.pref[key]=val;a.save();refresh();explain();if(key==='quality')a.quality(val);
     if(key==='volume'||key==='spellVolume')a.audio?.set(s.pref.volume,s.pref.spellVolume)
   }
  }
  $('editLayout').onclick=()=>{if(s.duel?.active){hint("请退出对战后调整布局");return}layout.start()};for(let b of $$('[data-tab]'))b.onclick=()=>tab(b.dataset.tab);
  tab('general')
 }
}
function view(){s.pref.view=s.pref.view===3?1:3;refresh();a.save();hint(s.pref.view===1?'第一人称':'第三人称')}
function pace(){
 if(s.duel?.active){hint("对战采用统一速度");return}
 const list=[.5,1,2,4,8];s.pref.speed=list[(list.indexOf(s.pref.speed)+1)%list.length];refresh();a.save();hint((s.flying?'飞行':'移动')+'速度　'+s.pref.speed+'×')
}
$('mode').onclick=()=>open('mode');$('book').onclick=()=>open('book');$('deck').onclick=()=>s.spells.cycle();
$('atlas').onclick=()=>open('atlas');$('settings').onclick=()=>open('settings');$('weather').onclick=()=>open('weather');$('view').onclick=view;
$('close').onclick=close;$('clear').onclick=()=>clean(true);$('sheet').onclick=e=>{if(e.target===$('sheet'))close()};$('fly').onclick=a.toggleFlight;$('pace').onclick=pace;
let arts=['fire','water','storm','dragon'];
for(let kind of arts){$(kind).onpointerdown=e=>{e.preventDefault();a.cast(kind)};$(kind).onclick=e=>{if(e.detail===0)a.cast(kind)}}
for(let key of ['up','down']){
 let b=$(key),prop=key==='up'?'rise':'drop';b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);s[prop]=1};b.onpointerup=b.onlostpointercapture=b.onpointercancel=()=>s[prop]=0
}
function stickPos(e){
 let rad=$('stick').getBoundingClientRect().width*.325,x=e.clientX-cx,z=e.clientY-cy,L=Math.max(rad,Math.hypot(x,z));setStick(x/L,z/L)
}
const stick=$('stick');
stick.onpointerdown=e=>{
 if(jid!==null)return;jid=e.pointerId;let r=stick.getBoundingClientRect();cx=r.left+r.width/2;cy=r.top+r.height/2;
 stick.classList.add('on');stick.setPointerCapture(jid);stickPos(e)
};
stick.onpointermove=e=>{if(jid===e.pointerId)stickPos(e)};
stick.onlostpointercapture=stick.onpointerup=stick.onpointercancel=e=>{if(jid===e.pointerId){jid=null;setStick(0,0);stick.classList.remove('on')}};
const cv=$('game');
cv.onpointerdown=e=>{if(!s.ready||s.menu||s.touring)return;cv.setPointerCapture(e.pointerId);contact.set(e.pointerId,{x:e.clientX,y:e.clientY,length:0})};
cv.onpointermove=e=>{
 let p=contact.get(e.pointerId);if(!p)return;let dx=e.clientX-p.x,dy=e.clientY-p.y;p.length+=Math.hypot(dx,dy);
 if(contact.size===2){
  const other=[...contact.values()].find(v=>v!==p);
  let f=Math.max(15,Math.hypot(p.x-other.x,p.y-other.y))/Math.max(15,Math.hypot(e.clientX-other.x,e.clientY-other.y));s.pref.radius=clamp(s.pref.radius*f,1.45,9)
 }else {
  let m=1.893*s.pref.sens/innerHeight;
  s.yaw+=dx*m*(s.pref.invertX?-1:1);s.pitch=clamp(s.pitch+dy*m*(s.pref.invertY?1:-1),-1.42,1.359)
 }
 p.x=e.clientX;p.y=e.clientY
};
cv.onpointerup=cv.onlostpointercapture=cv.onpointercancel=e=>{let p=contact.get(e.pointerId);if(p&&s.hide&&p.length<7)clean(false);contact.delete(e.pointerId)};
cv.onwheel=e=>{if(s.menu||s.touring)return;s.pref.radius=clamp(s.pref.radius*Math.exp(e.deltaY*.0012),1.45,9)};
window.oncontextmenu=e=>e.preventDefault();
addEventListener('pointerdown',()=>a.audio?.unlock(),true);
function back(e){
 if(s.touring){a.exitTour();e.preventDefault();return}
 if(keys.back()){e.preventDefault();return}
 if(s.menu==='layout'){layout.cancel();e.preventDefault();return}
 if(s.menu){close();e.preventDefault()}else if(s.riders?.driving){if(s.riders.stations[s.duel.local]>=0)s.riders.exit();else s.riders.interact();e.preventDefault()}else if(s.hide){clean(false);e.preventDefault()}
}
addEventListener('kaze:back',back);
const commands={interact:()=>s.riders.interact(),release:()=>s.riders.exit(),close,cycle:()=>s.spells.cycle(),pace,view,fly:()=>a.toggleFlight(),clean:()=>clean(!s.hide),home:()=>a.restore()};
for(let id of ['atlas','settings','weather','book','mode'])commands[id]=()=>open(id);
for(let id of arts)commands[id]=()=>a.cast(id);
addEventListener('keydown',e=>{
 if(e.target.closest?.('input')&&e.target.type!=='range'&&e.key!=='Escape')return;
 if(keys.codeOf(e)==='Escape'){if(!e.repeat)back(e);return}
 if(s.touring){e.preventDefault();return}
 keys.down(e,commands)
});
addEventListener('keyup',keys.up);addEventListener('blur',release);
function pulse(kind,ms){const btn=$(kind);btn.classList.add('cool');setTimeout(()=>btn.classList.remove('cool'),ms)}
const needle=$('needle');
function tick(){if(!s.hide)needle.setAttribute('transform','rotate('+(-s.yaw/D)+' 27 27)')}
return {tick,open,close,refresh,release,clean,hint,pulse,svg}
};
