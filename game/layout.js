// Touch HUD editor. Store normalized centres in the device's safe rectangle.
// Transforms keep the original CSS anchors in flow, including the hidden flight controls.
window.kazeLayout=function(s,api,ui){
 const $=id=>document.getElementById(id);
 const names={stick:'摇杆',pace:'速度',fly:'飞行',up:'上升',down:'下降',dragon:'水龙',storm:'鸣雷',water:'流刃',fire:'焰华',view:'人称',clear:'取景'};
 const ids=Object.keys(names),lower=ids.slice(0,9),clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
 const limit=document.createElement('div');limit.id='safeArea';document.body.append(limit);
 let toolbar=null,drag=null,active='stick',draft={},base={},rect={},bounds,scheduled=0;
 const copy=layout=>{
    const out={};for(const id of ids){
      const value=layout?.[id];
      if(Array.isArray(value)&&value.length===3&&value.every(Number.isFinite)){
       out[id]=[clamp(value[0],0,1),clamp(value[1],0,1),clamp(value[2],.8,1.45)]
      }
    }
    return out
 };
 s.pref.layout=copy(s.pref.layout);
 function position(id,x,y,scale,write=false){
    const ref=base[id],w=ref.width*scale,h=ref.height*scale;
    x=clamp(x,bounds.left+w/2,bounds.right-w/2);
    y=clamp(y,bounds.top+h/2,bounds.bottom-h/2);
    const tx=x-ref.left-ref.width/2,ty=y-ref.top-ref.height/2;
    $(id).style.transform='translate3d('+tx+'px,'+ty+'px,0) scale('+scale+')';
    rect[id]={x,y,w,h,scale};
    if(write)draft[id]=[(x-bounds.left)/bounds.width,(y-bounds.top)/bounds.height,scale]
 }
 function apply(){
    if($('hud').hidden)return;
    const entries=toolbar?draft:s.pref.layout,hidden=$('height').hidden;
    $('height').hidden=false;
    for(const id of ids)$(id).style.transform='';
    bounds=limit.getBoundingClientRect();
    if(bounds.width<150||bounds.height<100){$('height').hidden=hidden;return}
    for(let id of ids)base[id]=$(id).getBoundingClientRect();
    for(let id of ids){
      let def=base[id],v=entries[id];
      if(v)position(id,bounds.left+v[0]*bounds.width,bounds.top+v[1]*bounds.height,v[2]);
      else rect[id]={x:def.left+def.width/2,y:def.top+def.height/2,w:def.width,h:def.height,scale:1}
    }
    $('height').hidden=hidden;
    if(toolbar)validate()
 }
 function resized(){
   cancelAnimationFrame(scheduled);scheduled=requestAnimationFrame(apply)
 }
 function validate(){
    const regions={...rect};
    for(let id of ['atlas','weather','settings','mode','book','deck']){
      const r=$(id).getBoundingClientRect();
      regions[id]={x:r.left+r.width/2,y:r.top+r.height/2,w:r.width,h:r.height}
    }
    const bad=new Set(),all=Object.keys(regions);
    for(let i=0;i<all.length;i++)for(let j=i+1;j<all.length;j++){
     let a=all[i],b=all[j];if(!draft[a]&&!draft[b])continue;
     const A=regions[a],B=regions[b];
     if(Math.abs(A.x-B.x)<(A.w+B.w)*.5-.26*Math.min(A.w,B.w)&&
        Math.abs(A.y-B.y)<(A.h+B.h)*.5-.26*Math.min(A.h,B.h)){
       bad.add(a);bad.add(b)
     }
    }
    for(const id of ids)$(id).classList.toggle('badPlace',bad.has(id));
    $('layoutSave').disabled=!!bad.size;
    $('layoutStatus').textContent=bad.size?'请分开重叠按键':names[active]+'　'+Math.round(rect[active].scale*100)+'%';
    $('layoutStatus').classList.toggle('warn',!!bad.size);
    return !bad.size
 }
 function select(id){
   active=id;
   for(const k of ids)$(k).classList.toggle('chosenMove',id===k);
   $('layoutSize').value=Math.round(rect[id].scale*100);validate()
 }
 function finish(save){
   if(!toolbar||save&&!validate())return;
   if(save)s.pref.layout=copy(draft);
   drag=null;toolbar.remove();toolbar=null;
   for(let id of ids)$(id).classList.remove('chosenMove','badPlace','canMove');
   $('hud').classList.remove('editing');$('height').hidden=!s.flying;
   ui.release();apply();
   if(save){ui.close();if(api.save())ui.hint('触屏布局已保存')}
   else ui.open('settings')
 }
 function start(){
   ui.clean(false);s.menu='layout';$('sheet').hidden=true;$('height').hidden=false;
   $('notice').classList.remove('show');$('hud').classList.add('editing');
   for(let id of ids)$(id).classList.add('canMove');
   toolbar=document.createElement('section');toolbar.id='layoutBar';
   toolbar.innerHTML='<div><button id="layoutCancel">取消</button><button id="layoutMirror">左右互换</button><button id="layoutReset">重置</button><button id="layoutSave">保存</button></div>'+
    '<div><b id="layoutStatus"></b><input aria-label="按键大小" type="range" id="layoutSize" min="80" max="145" step="5"></div>'+
    '<small>拖动按键调整位置，选中后可缩放</small>';
   document.body.append(toolbar);
   draft=copy(s.pref.layout);apply();select('stick');
   // Android can suppress the compatibility click immediately after a drag.
   // Handle the primary touch on release and ignore its subsequent click.
   function bind(id,action){
     const b=$(id);let pointer=null;
     b.onpointerdown=e=>{
       if(e.pointerType==='mouse'||!e.isPrimary||b.disabled)return;
       pointer=e.pointerId;b.setPointerCapture(pointer);e.preventDefault()
     };
     b.onpointercancel=b.onlostpointercapture=()=>{pointer=null};
     b.onpointerup=e=>{
       if(pointer!==e.pointerId)return;
       pointer=null;e.preventDefault();
       if(!b.disabled&&b.contains(document.elementFromPoint(e.clientX,e.clientY)))action()
     };
     b.onclick=e=>{if(e.detail===0||!e.sourceCapabilities?.firesTouchEvents&&(!e.pointerType||e.pointerType==='mouse'))action()}
   }
   bind('layoutCancel',()=>finish(false));bind('layoutSave',()=>finish(true));
   bind('layoutReset',()=>{draft={};apply();select(active)});
   bind('layoutMirror',()=>{
     for(let id of lower){
       const r=rect[id];position(id,bounds.right+bounds.left-r.x,r.y,r.scale,true)
     }
     select(active)
   });
   $('layoutSize').oninput=e=>{
     let r=rect[active];position(active,r.x,r.y,Number(e.target.value)/100,true);validate()
   }
 }
 const hud=$('hud');
 function handle(e){
   if(!toolbar)return;
   e.stopImmediatePropagation();if(e.cancelable)e.preventDefault();
   if(e.type==='pointerdown'){
      const target=e.target.closest('.canMove');
      if(!target||drag)return;
      const id=target.id;select(id);
      target.setPointerCapture(e.pointerId);
      drag={id,p:e.pointerId,x:e.clientX-rect[id].x,y:e.clientY-rect[id].y};
   }else if(drag?.p===e.pointerId){
      if(e.type==='pointermove'){
        const x=e.clientX-drag.x,y=e.clientY-drag.y;
        position(drag.id,x,y,rect[drag.id].scale,true);
        const bar=toolbar.getBoundingClientRect();
        if(x>bar.left-12&&x<bar.right+12&&y>bar.top-18&&y<bar.bottom+18)
         toolbar.classList.toggle('bottomBar',y<innerHeight*.5);
        validate()
      }else drag=null
   }
 }
 for(const type of ['pointerdown','pointermove','pointerup','pointercancel','lostpointercapture','click'])hud.addEventListener(type,handle,true);
 addEventListener('resize',resized);addEventListener('kaze:insets',resized);
 addEventListener('blur',()=>{drag=null});
 resized();
 return {start,resized,cancel:()=>finish(false)}
};
