// Physical keyboard codes are translated to the simulation's original inputs.
// Each action keeps one primary and one optional secondary binding.
window.kazeKeys=function(s,api){
 const el=id=>document.getElementById(id);
 const actions=[
  ['forward','前进','KeyW','ArrowUp'],['back','后退','KeyS','ArrowDown'],
  ['left','向左','KeyA','ArrowLeft'],['right','向右','KeyD','ArrowRight'],
  ['boost','加速','ShiftLeft'],['pace','切换速度','KeyB'],
  ['fly','飞行 / 落地','KeyF'],['rise','上升','KeyE','Space'],['drop','下降','KeyQ','ControlLeft'],
  ['view','切换人称','KeyV'],['atlas','地图','KeyM'],['weather','天气','KeyT'],
  ['clean','隐藏界面','KeyH'],['home','回到落脚点','KeyR'],['settings','设置','KeyP'],
  ['fire','法术 Ⅰ','Digit1'],['water','法术 Ⅱ','Digit2'],['storm','法术 Ⅲ','Digit3'],['dragon','法术 Ⅳ','Digit4'],
  ['cycle','切换技能组','KeyG'],['book','魔法书','KeyL'],['mode','游戏模式','KeyU'],
  ['interact','操作火炮 / 引爆 / 下龙','KeyX'],['release','离开火炮','KeyZ']
 ];
 const defaults=()=>Object.fromEntries(actions.map(([id,name,key,alt])=>[id,[key,alt||'']]));
 const label=Object.fromEntries(actions.map(([id,name])=>[id,name]));
 const pretty={ArrowUp:'↑',ArrowDown:'↓',ArrowLeft:'←',ArrowRight:'→',Space:'空格',ControlLeft:'左 Ctrl',ControlRight:'右 Ctrl',ShiftLeft:'左 Shift',ShiftRight:'右 Shift',
  Backquote:'`',Minus:'−',Equal:'=',BracketLeft:'[',BracketRight:']',Semicolon:';',Quote:"'",Comma:',',Period:'.',Slash:'/',Backslash:'\\',Backspace:'退格',Enter:'回车',Delete:'删除'};
 const supported=c=>typeof c==='string'&&(/^(Key[A-Z]|Digit[0-9]|Numpad([0-9]|Add|Subtract|Decimal|Divide|Multiply|Enter)|Home|End|PageUp|PageDown|Insert)$/.test(c)||Object.prototype.hasOwnProperty.call(pretty,c));
 // Android keyboards sometimes send a logical key without a hardware scan code.
 // Use the same conversion on keydown and keyup to avoid stuck movement.
 const logical={' ':'Space',Spacebar:'Space',Esc:'Escape',Up:'ArrowUp',Down:'ArrowDown',Left:'ArrowLeft',Right:'ArrowRight',
   '-':'Minus','=':'Equal','[':'BracketLeft',']':'BracketRight',',':'Comma','.':'Period','/':'Slash',';':'Semicolon',"'":'Quote','\\':'Backslash','`':'Backquote'};
 const legacy={8:'Backspace',13:'Enter',16:'ShiftLeft',17:'ControlLeft',27:'Escape',32:'Space',33:'PageUp',34:'PageDown',35:'End',36:'Home',37:'ArrowLeft',38:'ArrowUp',39:'ArrowRight',40:'ArrowDown',45:'Insert',46:'Delete'};
 function codeOf(e){
   if(supported(e.code)||e.code==='Escape')return e.code;
   const k=e.key||'';
   if(/^[a-z]$/i.test(k))return 'Key'+k.toUpperCase();
   if(/^[0-9]$/.test(k))return (e.location===3?'Numpad':'Digit')+k;
   if(k==='Shift'||k==='Control')return k+(e.location===2?'Right':'Left');
   if(supported(k)||k==='Escape')return k;
   if(Object.prototype.hasOwnProperty.call(logical,k))return logical[k];
   const n=e.keyCode;
   if(n>=65&&n<=90)return 'Key'+String.fromCharCode(n);
   if(n>=48&&n<=57)return 'Digit'+(n-48);
   return legacy[n]||''
 }
 const display=c=>c?(pretty[c]||c.replace(/^(Key|Digit)/,'').replace('Numpad','Num ')):'＋';
 const held=new Map(),lookup=new Map();
 let task=null,swap=null;
 function valid(keys){
   const seen=new Set();
   return actions.every(([id])=>Array.isArray(keys?.[id])&&keys[id].length===2&&keys[id].every((c,i)=>{
    if(!i&&!c)return false;
    if(c==='')return true;
    if(!supported(c)||seen.has(c))return false;
    seen.add(c);return true
   }))
 }
 // Upgrade 1.1 bindings without reclaiming any keys already chosen by the player.
 if(s.pref.bindings&&typeof s.pref.bindings==='object'&&!Array.isArray(s.pref.bindings)){
   const taken=new Set(Object.values(s.pref.bindings).flat());
   for(const [id,,key] of actions.slice(-5))if(!s.pref.bindings[id]){
     const code=[key,...'GULYIOJKNZXCV'.split('').map(v=>'Key'+v),'Digit9','Digit8','Digit7'].find(v=>!taken.has(v));
     s.pref.bindings[id]=[code,''];taken.add(code)
   }
 }
 if(!valid(s.pref.bindings))s.pref.bindings=defaults();
 function index(){
   lookup.clear();
   for(let [id,name,canonical] of actions)s.pref.bindings[id].forEach((c,i)=>{if(c)lookup.set(c,{id,i,canonical})});
 }
 index();
 function release(){held.clear();s.keys.clear()}
 function cancel(){
  task=null;swap=null;el('bindPrompt')?.remove();
 }
 function prompt(title,detail,buttons){
  el('bindPrompt')?.remove();
  const area=document.createElement('div');area.id='bindPrompt';area.setAttribute('role','dialog');area.setAttribute('aria-modal','true');
  area.innerHTML='<section><b></b><p></p><div></div></section>';
  area.querySelector('b').textContent=title;area.querySelector('p').textContent=detail;
  for(const [text,fn] of buttons){
    const b=document.createElement('button');b.textContent=text;b.onclick=fn;
    area.querySelector('div').append(b)
  }
  el('sheet').append(area)
 }
 function apply(next){
   if(!valid(next))return;
   cancel();release();s.pref.bindings=next;index();api.save();draw(true)
 }
 function assign(code){
   let {id,i}=task,old=s.pref.bindings[id][i],other=lookup.get(code);
   if(code===old){cancel();return}
   const next=JSON.parse(JSON.stringify(s.pref.bindings));next[id][i]=code;
   if(other){
    if(!old&&!other.i){
     prompt(display(code)+' 是「'+label[other.id]+'」的主键','请先为该动作更换主键，或按其他键。',[['取消',cancel]]);return
    }
    next[other.id][other.i]=old;
    swap=next;
    prompt('按键已分配给「'+label[other.id]+'」','将 '+display(code)+' 用于「'+label[id]+'」'+(old?'，原位置会换成 '+display(old)+'。':'，同时移除原有的备用键。'),[['取消',cancel],[old?'互换按键':'移至此处',()=>apply(next)]]);
    return
   }
   apply(next)
 }
 function listen(id,i){
   release();task={id,i};swap=null;
   const options=[['取消',cancel]];
   if(i&&s.pref.bindings[id][i])options.push(['清除备用键',()=>assign('')]);
   prompt('为「'+label[id]+'」按下新键','支持字母、数字、方向键和常用功能键。按 Esc 取消。',options)
 }
 function draw(keep=false){
   const root=el('keyList'),scroll=el('content').scrollTop;
   root.replaceChildren();
   for(const [id,name] of actions){
    const row=document.createElement('div');row.className='keyRow';
    const text=document.createElement('span');text.textContent=name;row.append(text);
    s.pref.bindings[id].forEach((c,i)=>{
      const key=document.createElement('button');key.dataset.bind=id;key.dataset.slot=i;
      key.textContent=display(c);key.classList.toggle('empty',!c);
      key.setAttribute('aria-label',name+(i?'备用键':'主键')+' '+(c?display(c):'未设置'));
      key.onclick=()=>listen(id,i);row.append(key)
    });
    root.append(row)
   }
   if(keep)el('content').scrollTop=scroll
 }
 function render(container){
   container.innerHTML='<div class="keyHelp"><span>点主键或右侧备用键，再按下新键。需连接键盘。</span><button id="resetKeys">恢复默认</button></div><div id="keyList"></div>';
   draw();
   el('resetKeys').onclick=()=>{swap=true;prompt('恢复默认键位？','只会重置键盘，触屏布局和方向设置保持不变。',[['取消',cancel],['恢复默认',()=>apply(defaults())]])}
 }
 function back(){if(!task&&!swap)return false;cancel();return true}
 function down(e,commands){
   if(!s.ready)return;
   const c=codeOf(e);
   if(task||swap){
    e.preventDefault();
    if(e.repeat)return;
    if(c==='Escape'){cancel();return}
    if(!task||swap)return;
    if(!supported(c)||e.altKey||e.metaKey||e.isComposing){
     el('bindPrompt').querySelector('p').textContent='此键由系统保留，请再按一个字母、数字或方向键。';return
    }
    assign(c);return
   }
   if(s.menu==='layout'||e.altKey||e.metaKey||e.isComposing)return;
   const action=lookup.get(c);
   if(!action||e.ctrlKey&&!c.startsWith('Control'))return;
   if(s.menu){
    if(!e.repeat&&['settings','atlas','weather','mode','book'].includes(action.id)&&action.id===s.menu){e.preventDefault();commands.close()}
    return
   }
   e.preventDefault();
   if(e.repeat||held.has(c))return;
   api.audio?.unlock();
   if(commands[action.id]){commands[action.id]();return}
   held.set(c,action.canonical);s.keys.add(action.canonical)
 }
 function up(e){
   const c=codeOf(e),key=held.get(c);held.delete(c);
   if(key&&![...held.values()].includes(key))s.keys.delete(key)
 }
 const key=id=>display(s.pref.bindings[id][0]);
 function guide(){
  return '键盘　'+['forward','left','back','right'].map(key).join(' ')+' 移动　'+key('fly')+' 飞行　'+key('rise')+' / '+key('drop')+' 升降　'+key('view')+' 人称　'+['fire','water','storm','dragon'].map(key).join(' ')+' 法术　'+key('atlas')+' 地图　'+key('clean')+' 隐藏界面　'+key('settings')+' 设置　'+key('cycle')+' 换组　'+key('book')+' 魔法书　'+key('mode')+' 对战'
 }
 return {down,up,release,cancel,render,back,guide,codeOf}
};
