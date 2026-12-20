window.kazeGrimoire=function(s,a){
 const $=id=>document.getElementById(id),V=THREE.Vector3;
 const presets=[['fire','water','pilot','dragon'],['tsunami','portal','exile','blink'],['shield','ride','pilot','heal']];
 const slots=['fire','water','storm','dragon'],names=['元素','潮汐','御龙'];
 const data={
 // title, effect, damage, cooldown, reach, speed, hit radius, icon
 fire:['焰华','迅速发射火球',17,1.55,30,32,2,'fire'],
 water:['流刃','切开前方的水刃',13,1.15,28,34,2.3,'water'],
 pilot:['御水龙','拖动操控龙头，碰撞或再次按键引爆',43,9.5,155,12,1.67,'dragon'],
 ride:['乘龙行','召唤坐骑自由飞行，羽翼或下龙键解骑',0,2.5,0,0,0,'M2 8l6 3 4-8 4 8 6-3-4 9H6zM3 20q4-3 9 0t9 0'],
 storm:['鸣雷','短延迟落雷',22,3.3,34,54,2.45,'storm'],
 dragon:['苍澜水龙','水龙穿过战场',32,6.8,42,19,4.6,'dragon'],
 tsunami:['沧海啸','宽阔巨浪，波峰高达七米',36,8.5,39,17,11,'M2 17q3-1 5-7t9-5q4 1 5 6-8-5-9 3t10 3M2 20q5-4 10 0t10-1'],
 portal:['回归阵','首次留下印记，再施法返回。漫游时可跨图',0,1.1,0,0,0,'M12 2a7 10 0 1 1-.1 0M12 5a4 7 0 1 0 .1 0M2 20h20'],
 exile:['异域转移','直线发射，命中才会转移对手',12,10,51,30,1.32,'M4 5h16L4 19h16L4 5M2 12h4m12 0h4'],
 blink:['闪现','沿视线跃迁至多八米',0,3.5,0,0,0,'M4 3l9 9-9 9m8-18 9 9-9 9'],
 ice:['霜棘','冰晶命中后减速 3 秒',16,4,32,22,2.9,'M12 2v20M3 7l18 10M3 17 21 7M9 4l3 3 3-3M9 20l3-3 3 3'],
 meteor:['星陨','唤来一束灼热流星',28,5.5,33,17,3.6,'M20 3L6 9a6 6 0 1 0 8 9zM16 8l-5 6M8 13a2 2 0 1 0 .1 0'],
 shield:['金羽结界','免疫伤害与控制 2.5 秒',0,10,0,0,0,'M12 2l9 4q0 12-9 16Q3 18 3 6zM7 11l4 4 6-7'],
 heal:['新绿','回复 24 点生命',0,13,0,0,0,'M9 3h6v6h6v6h-6v6H9v-6H3V9h6z']
 };
 const info=Object.fromEntries(Object.entries(data).map(([id,[title,desc,dmg,cd,range,speed,radius,path]])=>[id,{title,desc,dmg,cd,range,speed,radius,path}]));
 const valid=id=>typeof id==='string'&&Object.prototype.hasOwnProperty.call(info,id);
 let book=presets.map((row,i)=>{
   const r=s.pref.book?.[i];
   if(!s.pref.riderBook&&[0,2].includes(i)&&r?.join?.(',')===(i===0?'fire,water,storm,dragon':'ice,meteor,shield,heal'))return row.slice();
   return Array.isArray(r)&&r.length===4&&r.every(valid)&&new Set(r).size===4?r:row.slice()
 }),page=[0,1,2].includes(s.pref.deck)?s.pref.deck:0,selected=0;
 let anchor=null,marker=null,cool={};
 function glyph(id){
   let path=info[id].path;
   return slots.includes(path)?a.ui.svg(path):'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linejoin="round" stroke-linecap="round"><path d="'+path+'"/></svg>'
 }
 function draw(save=false){
   $('deck').innerHTML='↻　'+names[page]+'　'+(page+1)+'/3';
   slots.forEach((slot,i)=>{
     const id=book[page][i],el=$(slot);el.dataset.art=id;
     el.setAttribute('aria-label',info[id].title);el.title=info[id].title;el.innerHTML=glyph(id)+'<small hidden></small>'
   });
   if(save){s.pref.riderBook=true;s.pref.book=book;s.pref.deck=page;a.save()}
   counters()
 }
 function counters(){
   for(let i=0;i<4;i++){
     const el=$(slots[i]),v=(cool[book[page][i]]||0)-s.t,label=el.lastElementChild;
     el.classList.toggle('cool',v>0);label.hidden=v<=0;
     if(v>0){const text=v<1?v.toFixed(1):String(Math.ceil(v));if(label.textContent!==text)label.textContent=text}
   }
 }
 function cycle(){if(s.menu)return;page=(page+1)%3;draw(true);a.ui.hint(book[page].map(id=>info[id].title).join('　·　'))}
 function panel(el){
   el.innerHTML='<div class="atlasTabs">'+names.map((name,i)=>'<button class="'+(page===i?'current':'')+'" data-page-index="'+i+'">'+name+'</button>').join('')+
   '<button id="bookReset">还原本组</button></div><div class="slots">'+book[page].map((id,i)=>'<button data-slot="'+i+'" class="'+(selected===i?'chosen':'')+'">'+(i+1)+'　'+info[id].title+'</button>').join('')+
   '</div><p class="fine">先选上方槽位，再点法术替换。对战中切换技能组不会清除冷却。</p><div class="library">'+Object.entries(info).map(([id,m])=>
     '<button data-equip="'+id+'" class="'+(book[page][selected]===id?'chosen':'')+'">'+glyph(id)+'<span><b>'+m.title+'</b>　'+(m.dmg?m.dmg+' 伤害 · ':'')+m.cd+' 秒<small>'+m.desc+'</small></span></button>').join('')+'</div>';
   const rerender=()=>{draw(true);panel(el)};
   for(const b of el.querySelectorAll('[data-page-index]'))b.onclick=()=>{page=+b.dataset.pageIndex;rerender()};
   for(const b of el.querySelectorAll('[data-slot]'))b.onclick=()=>{selected=+b.dataset.slot;panel(el)};
   for(const b of el.querySelectorAll('[data-equip]'))b.onclick=()=>{
     let r=book[page],id=b.dataset.equip,j=r.indexOf(id);
     if(j!==-1)r[j]=r[selected];r[selected]=id;rerender()
   };
   $('bookReset').onclick=()=>{book[page]=presets[page].slice();rerender()}
 }
 function dir(){
   return new V(Math.sin(s.yaw)*Math.cos(s.pitch),Math.sin(s.pitch),-Math.cos(s.yaw)*Math.cos(s.pitch))
 }
 function show(id,pos,d){
   const origin=pos.clone().addScaledVector(d,.68);origin.y+=1.17;
   if(!a.magic.cast(id,origin,d))a.fx.cast(id,pos,d);
   a.audio?.cast(slots.includes(id)?id:id==='meteor'?'fire':id==='tsunami'?'dragon':'water')
 }
 function blink(pos,d,fly){
   let to=pos.clone();
   for(let i=0;i<40;i++){
     const p=to.clone().addScaledVector(d,.2);if(!fly)p.y=to.y;
     const q=a.support(p.x,p.z,p.y);if(q.wall||q.ceiling-p.y<1.55||q.floor>p.y+.4)break;
     p.y=fly?Math.max(p.y,q.floor+.2):q.floor;to=p
   }
   return to
 }
 async function free(id,d){
   if(['pilot','ride','exile'].includes(id)){s.riders.start(0,id,s.pos,d);return}
   show(id,s.pos,d);
   if(id==='portal'){
     if(!anchor){
       anchor={pos:s.pos.clone(),yaw:s.yaw,map:s.id,fly:s.flying};
       marker=a.fx.cast(id,s.pos,d,true);a.ui.hint('已在'+s.cfg[s.id][0]+'留下印记 · 再次施法返回')
     }else{
       const back=anchor;anchor=null;marker?.();marker=null;
       if(back.map!==s.id&&!await a.travel(back.map))return;
       a.place(back.pos,back.yaw,back.fly);a.fx.cast('portal',s.pos,dir())
     }
   }else if(id==='blink')a.place(blink(s.pos,d,s.flying),s.yaw,s.flying)
 }
 function use(slot){
   const id=book[page][slots.indexOf(slot)];
   if(s.riders.driving||s.riders.riding&&id==='ride'){s.riders.interact();return false}
   if(!valid(id)||cool[id]>s.t||s.duel.locked)return false;
   if(s.riders.riding&&['blink','portal'].includes(id)){a.ui.hint('请先下龙再位移');return false}
   if(s.duel.active){if(!s.duel.cast(id,dir()))return false}
   else free(id,dir());
   s.lastSpell[id]=performance.now();cool[id]=s.t+(s.duel.active?info[id].cd:Math.min(1.5,info[id].cd*.46));counters();return true
 }
 draw();
 return {use,show,info,valid,blink,cycle,panel,tick(dt){counters();a.fx.update(dt)},reset(){s.riders.clear();marker?.();marker=anchor=null;cool={};a.fx.clear();a.magic.clear();counters()}}
};
