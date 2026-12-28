/* 风见町 | Local stereo soundscape. Every waveform, including the footsteps and
 * spell cues, is synthesized here. No external audio or per-frame oscillators.
 * The browser resamples the 24 kHz source buffers to the device output rate. */
(function(){
'use strict';
const SR=24000,TAU=Math.PI*2,{sin,cos,exp,sqrt,min,max,abs}=Math,clamp=x=>min(1,max(0,x));
const wetMaps=['lake','coast','garden','tide1','tide2','tide3','tide4','tide5'];
function turn(x){x=clamp(x);return x*x*(3-2*x)}
function randomSource(seed){
  return ()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
}
// All scheduled events of a spell share the same buffer clock, including the
// stereo sweep and impact. One voice suffices regardless of particle count.
function studio(ctx,seconds,seed){
  const num=Math.floor(SR*seconds),out=ctx.createBuffer(2,num,SR),l=out.getChannelData(0),r=out.getChannelData(1);
  const rand=randomSource(seed);
  function tone(start,dur,first,last,amp,pan,decay=0,attack=.01,mod=0){
    let n=Math.floor(start*SR),N=Math.floor(dur*SR),end=min(num,N+n);
    const a=amp*sqrt(.5-.5*pan),b=amp*sqrt(.5+.5*pan);
    let w=0;
    for(let i=n;i<end;i++){
      let t=(i-n)/SR,u=(i-n)/N;
      let hz=first+(last-first)*(u*(2-u))+(mod?mod*sin(32*t):0);
      w+=TAU*hz/SR;
      const f=sin(w)*turn(t/attack)*turn((1-u)*5.5)*(decay?exp(-t/decay):1);
      l[i]+=a*f;r[i]+=b*f
    }
  }
  function wind(start,dur,lo,hi,endFactor,amp,pan,panEnd,attack=.24,decay=0,trill=0){
    let n=Math.floor(start*SR),N=Math.floor(dur*SR),end=min(num,N+n);
    const u1=1-exp(-lo*TAU/SR),u2=1-exp(-hi*TAU/SR);
    let a=0,b=0;
    for(let i=n;i<end;i++){
      const u=(i-n)/N,t=u*dur,f=1+(endFactor-1)*u,x=rand()-.5;
      a+=(x-a)*min(.98,u1*f);b+=(x-b)*min(.98,u2*f);
      const m=pan+(panEnd-pan)*turn(u),v=amp*(b-a)*turn(t/attack)*turn((1-u)*1.63)*
           (decay?exp(-t/decay):1)*(trill?.68+.32*sin(t*trill*TAU):1);
      l[i]+=v*sqrt(.5-.5*m);r[i]+=v*sqrt(.5+.5*m)
    }
  }
  function chime(at,f,g,pan=.12,length=.48){
    tone(at,length,f,f*.999,g,pan,length*.227,.0032,.6);
    tone(at,length*.78,f*2.006,f*1.999,g*.24,-pan*.34,length*.081,.002);
    tone(at,length*.46,f*3.15,f*3.144,g*.078,pan,length*.057,.003)
  }
  function drops(at,length,count,g,base=764){
    for(let j=0;j<count;j++){
      const t=at+length*rand(),f=base*(.49+rand()*.85);
      tone(t,.071,f,f*1.65,(.28+.72*rand())*g,rand()*1.5-.75,.012,.0025)
    }
  }
  function finish(level,peak=.49,echo=0){
    // Short, crossed outdoor reflections. No feedback path.
    if(echo)for(let i=num-1;i>2023;i--){
      l[i]+=echo*(r[i-939]+.56*l[i-1673]);r[i]+=echo*(l[i-1197]+.48*r[i-2024]);
    }
    let sum=0,hi=1e-7;
    for(let i=0;i<num;i++){
      const w=min(1,i/33,(num-1-i)/176);
      l[i]*=w;r[i]*=w;
      hi=max(hi,abs(l[i]),abs(r[i]));
      sum+=l[i]*l[i]+r[i]*r[i]
    }
    const k=min(level/sqrt(sum/(2*num)+1e-14),peak/hi);
    for(let i=0;i<num;i++){l[i]*=k;r[i]*=k}
    return out
  }
  return {tone,wind,chime,drops,finish,rand,l,r,num}
}
function synthSpell(ctx,name){
  const durations={fire:2.55,water:2.92,dragon:5.54,storm:3.17};
  const {tone,wind,chime,drops,finish,rand}=studio(ctx,durations[name],437);
  const fire=name==='fire',storm=name==='storm',dragon=name==='dragon';
  // Each element has a brief identifying interval and an energy release.
  const fundamental=fire?294:storm?494:dragon?247:392;
  chime(.002,fundamental,.079,-.13,.46);
  chime(.095,fundamental*1.498,.048,.16,.44);
  wind(0,.51,380,1820,2.12,.82,-.26,.31,.23);
  if(fire){
    // Ignition, corkscrewing air, individual embers and the 1.46 s burst.
    tone(.21,.25,127,57,.116,-.06,.11,.021);
    wind(.12,1.09,36,724,.71,2.63,-.32,.4,.176,0,9);
    wind(.36,.96,704,2950,.27,.91,.49,-.31,.04,.31,6);
    wind(.82,.58,134,610,.55,1.84,-.26,.11,.13);
    for(let j=0;j<34;j++){
      const t=.16+1.83*rand(),r=.42+rand()*.57;
      wind(t,.024+rand()*.046,670,4280,r,.38*r,rand()-.5,rand()-.5,.001,.014)
    }
    tone(1.453,.37,108,51,.17,.09,.117,.006);
    wind(1.445,.92,51,764,.32,2.87,-.05,.13,.016,.284);
    wind(1.469,.45,498,2865,.31,1.31,-.35,.34,.008,.116)
  } else if(name==='water'){
    // Wet glass, overlapping side swishes and ripples.
    chime(.219,1174,.044,.28,.74);
    wind(.19,.73,337,3380,.42,1.05,-.48,.64,.206);
    wind(.64,.86,216,2117,.61,1.24,.51,-.64,.145);
    wind(1.044,.473,273,1399,1.61,.83,-.37,.26,.083);
    drops(.22,1.19,24,.105);
    wind(1.553,1.05,84,876,.51,1.75,-.4,.36,.024,.42);
    wind(1.59,.76,1100,5360,.32,.77,.4,-.39,.043,.23);
    tone(1.568,.27,133,70,.129,-.08,.13,.015);
    drops(1.62,.58,23,.115,577);
    chime(1.77,587.33,.043,.31,.98)
  } else if(dragon){
    // The dragon emerges on the left, crosses the view, returns to the left
    // at 2.3 s and climbs before diving towards the centre.
    chime(.217,493.89,.067,.36,1.13);
    wind(.16,.99,77,795,1.42,2.58,-.1,-.58,.19,0,12);
    wind(.38,1.66,352,2133,.66,.87,-.69,.47,.57);
    for(let j=1;j<=6;j++){
      const amp=.12/Math.pow(j,.77);
      tone(.28,1.33,86*j,138*j,amp,-.41,0,.32,j*2.38);
      tone(1.27,1.19,138*j,78*j,amp*.93,.45,0,.24,j*2.31)
    }
    wind(.91,1.44,61,977,.58,1.88,-.48,.63,.51,0,19);
    wind(1.69,1.24,190,1551,.51,2.51,.65,-.53,.34);
    wind(2.1,1.06,691,2921,.37,.78,.22,-.68,.115);
    drops(1.89,.95,24,.083,653);
    tone(2.38,1.54,251,332,.043,-.38,0,.27,2.4);
    wind(2.49,1.51,98,762,.71,1.94,-.61,.51,.3);
    wind(3.24,1.08,326,1934,.49,1.23,.46,.08,.327);
    wind(4.253,1.18,46,810,.27,3.48,0,.18,.016,.419);
    wind(4.268,.92,558,3737,.49,1.29,.34,-.62,.045,.312);
    tone(4.24,.62,105,58,.203,-.04,.196,.011);
    drops(4.3,.69,29,.1,698);
    chime(4.362,494,.038,.16,1.01)
  } else if(storm){
    [988,1479,1318].forEach((f,i)=>chime(.18+.114*i,f,.038,(i-1)*.39,.45));
    wind(.29,.96,155,1738,.3,1.37,.28,-.59,.18,0,32);
    for(let i=0;i<12;i++){
      const t=1.214+rand()*.89;
      wind(t,.117,725,5850,.231,.7,rand()-.5,rand()-.5,.002,.029,54);
      tone(t,.061,238+481*rand(),121,.066,rand()-.5,.019,.0014)
    }
    wind(1.305,.563,56,1464,.321,1.79,-.37,.46,.026,.3);
    wind(1.812,.731,242,3631,.19,1.67,-.54,.27,.006,.15);
    wind(1.87,1.21,36,638,.23,3.35,.07,.24,.018,.49,12.9);
    wind(2.023,1.04,38,568,.34,1.84,.38,-.47,.084,.44,6.29);
    tone(1.87,.72,94,48,.197,-.09,.31,.019)
  }
  return finish(.068,.485,.153)
}
function artillery(ctx,impact){
  const {tone,wind,finish,rand}=studio(ctx,impact?2.3:1.62,impact?3919:3920);
  if(impact){
    // Rolling low blast followed by scattered wood and masonry impacts.
    tone(0,.55,136,51,.34,0,.169,.003);
    wind(0,1.95,43,1233,.18,3.45,-.11,.24,.012,.63);
    wind(.012,.46,860,5310,.29,1.41,.19,-.31,.004,.081);
    for(let i=0;i<36;i++){
      const t=.081+rand()**2*1.42,p=rand()*1.7-.85;
      wind(t,.056+rand()*.096,287,2200+rand()*3100,.21,.49/(1+t),p,p,.002,.041);
      tone(t,.107,228+rand()*320,112,.041/(1+t),p,.022,.002)
    }
  }else{
    // A short muzzle crack with a descending pressure wave and wall reflections.
    wind(0,.14,733,6130,.19,2.92,0,.09,.002,.038);
    tone(.006,.47,171,56,.44,0,.113,.005);
    wind(.006,.82,48,932,.28,4.16,-.04,.06,.009,.231);
    wind(.139,.94,70,826,.43,1.61,-.48,.41,.017,.357);
    wind(.318,1.15,45,596,.51,.94,.43,-.57,.032,.463)
  }
  return finish(.084,.55,.179)
}
function foot(ctx,soft,wet,variant){
  const {tone,wind,drops,finish}=studio(ctx,.371,73+variant*1739);
  const s=variant?-.11:.11;
  for(const [t,p] of [[.026,1],[.083,.51]]){
    wind(t,.119,83,soft?728:1040,.51,p,s,s,.003,.028);
    wind(t+.0018,.091,625,soft?2287:4002,.36,p*.24,s,s,.001,.019);
    tone(t,.153,soft?151:186,76,.064*p,s,.041,.006)
  }
  wind(0,.069,465,2368,.77,.118,-s,s,.022,.052);
  wind(.097,.161,310,soft?3103:1774,.65,.192,s,-s,.023,.057,42);
  if(wet){
    wind(.024,.184,968,5849,.51,.267,s,-s,.004,.067);
    drops(.052,.094,4,.027,1244)
  }
  return finish(soft?.026:.03,.193,.118)
}
function call(ctx,i){
  const {tone,wind,finish,rand}=studio(ctx,2.78,8323+71*i);
  if(i===3){
    for(let j=0;j<6;j++){
      let t=.13+.412*j;
      for(let k=0;k<3;k++)tone(t+.046*k,.055,3467,3627,.031,.03,.026,.005,26)
    }
    return finish(.011,.064,.09)
  }
  if(i===4){
    wind(0,2.52,2381,4738,.87,.48,-.28,.18,.489,0,81);
    wind(.23,2.36,1162,2638,.66,.33,.45,-.39,.37,0,62);
    return finish(.013,.073)
  }
  const calls=[
    [[.01,.241,1607,2454],[.323,.121,2353,1803],[.546,.105,2261,1693]],
    [[.006,.107,2116,1763],[.136,.175,1673,2482],[.516,.162,1982,1375],[.752,.113,1968,2282]],
    [[0,.32,1139,1471],[.373,.18,1572,968],[.737,.144,1307,1149]]
  ][i];
  for(const [at,dur,from,to] of calls){
    const amp=.11+rand()*.041,pan=.38*rand()-.19;
    tone(at,dur,from,to,amp,pan,dur*1.05,.022,46);
    tone(at,dur*.881,from*2.001,to*2.003,amp*.125,-pan,dur*.53,.013,89);
    wind(at,dur,854,2503,.71,.144,pan,pan,.012,dur*.48)
  }
  return finish(.011,.058,.24)
}

// Four stereo noise beds are sculpted with different filter bandwidths.
// The middle and side fields are generated separately to preserve mono playback.
function bed(ctx,index){
  const spec=[
    [5.91,59,472,1817,.14],  // background wind and distant streets
    [6.67,96,974,3948,.48],  // water
    [7.31,178,1218,5748,.89],// rain on eaves
    [4.83,79,664,3411,.28]   // air past the listener
  ][index];
  const [seconds,lo,hi,sheen,edge]=spec;
  const {l,r,num,rand,finish}=studio(ctx,seconds,4395+index);
  const a=1-exp(-TAU*lo/SR),b=1-exp(-TAU*hi/SR),c=1-exp(-TAU*sheen/SR);
  let m=0,n=0,o=0,p=0,q=0,t=0;
  for(let i=0;i<num;i++){
    const mid=rand()-.5,side=(rand()-.5)*(index===0?.59:.83);
    m+=a*(mid-m);n+=b*(mid-n);o+=c*(mid-o);
    p+=a*(side-p);q+=b*(side-q);t+=c*(side-t);
    const u=n-m+edge*(o-n),v=q-p+edge*(t-q);
    l[i]=u+v;r[i]=u-v
  }
  if(index===2){
    // Tiny sparse resonances of drops hitting tile, trees and the street.
    for(let j=0;j<2390;j++){
      const start=Math.floor(rand()*(num-1240)),hz=537+rand()**2*3441,g=.043+rand()**4*.369;
      let phase=0,amp=g,dl=rand(),dec=.977+rand()*.017;
      for(let k=0;k<721;k++){
        phase+=(1+k*.0018)*hz*TAU/SR;
        const v=sin(phase)*amp; amp*=dec;
        l[start+k]+=v*dl;r[start+k]+=v*(1-dl)
      }
    }
  }
  return finish(.12,.67)
}
function body(ctx){
  const {chime,finish}=studio(ctx,2.87,8473);
  chime(0,1348,.041,-.26,1.36);chime(.219,1513,.012,.089,.88);
  chime(.721,1354,.025,.43,1.58);
  return finish(.006,.043,.24)
}
window.kazeSound=function kazeSound(){
 const rnd=randomSource(3137),cache=new Map(),loops=[],voices=new Map();
 let ctx=null,master,limiter,ambient,filter,sceneBus,spellBus,canPlay=false,halted=false,volume=1,spellVolume=1,mutedTimer=0;
 let map='steps',weather='spring',clock=0,nextBird=1.85,nextBug=3.4,nextBell=13.2,footTimer=.05,side=0,lastWalk=false;
 let smoothedSpeed=0,lastBlend=-1,lastFly=false,duck=0;
 const generators={
   cannon:()=>artillery(ctx,false),blast:()=>artillery(ctx,true),
   fire:()=>synthSpell(ctx,'fire'),water:()=>synthSpell(ctx,'water'),
   dragon:()=>synthSpell(ctx,'dragon'),storm:()=>synthSpell(ctx,'storm'),bell:()=>body(ctx)
 };
 function buffer(key,fn){
   if(!cache.has(key))cache.set(key,fn());
   return cache.get(key)
 }
 function target(param,value,time=.15){
   param.setTargetAtTime(value,ctx.currentTime,time)
 }
 function toneBed(index){
   if(loops[index]||!ctx)return;
   const src=ctx.createBufferSource(),gain=ctx.createGain();
   src.buffer=buffer('air'+index,()=>bed(ctx,index));
   src.loop=true;gain.gain.value=0;
   src.connect(gain);gain.connect(ambient);src.start();
   loops[index]={src,gain}
 }
 function layer(i,level,lag=.55){
   if(loops[i])target(loops[i].gain.gain,level,lag)
 }
 function mix(flying,force=false){
   if(!ctx||(!force&&clock-lastBlend<.13&&flying===lastFly))return;
   lastBlend=clock;lastFly=flying;
   const rain=weather==='rain',night=weather==='night',coast=map==='coast'||map.startsWith('tide'),lake=map==='lake';
   const flight=flying?min(1,smoothedSpeed/12):0;
   const swell=.54+.31*sin(.95*clock)+.14*sin(.63*clock+1.4);
   const wind=1+.189*sin(.71*clock)+.16*sin(.279*clock+3);
   const water=coast?.099+.149*turn(swell):lake?.071+.058*swell:map==='garden'?.057+.035*swell:0;
   layer(0,wind*(map==='city'?.153:night?.079:.11)*(rain?.68:1));
   layer(1,water*(rain?.56:1));
   layer(2,rain?.205+.016*sin(clock*.613):0);
   layer(3,flying?.064+.185*sqrt(flight):0,.235);
   if(loops[3])target(loops[3].src.playbackRate,.79+flight*.44,.46);
   target(ambient.gain,(clock<duck?.64:1)*(flying?.89:1),.27);
 }
 function apply(){
    if(!ctx)return;
    clearTimeout(mutedTimer);
    const live=!!((volume||spellVolume)&&canPlay&&!halted);
    target(sceneBus.gain,volume,.012);target(spellBus.gain,spellVolume,.012);
    // Muting one channel should end its active cues without cutting off the other.
    for(const [src,bus] of voices)if(!live||!(bus===spellBus?spellVolume:volume)){
      try{src.stop(ctx.currentTime+.061)}catch(e){}
    }
    if(live){
      if(ctx.state==='suspended'||ctx.state==='interrupted')ctx.resume().catch(()=>{});
      target(master.gain,1,.071);mix(lastFly,true)
    }else{
      target(master.gain,0,.012);
      mutedTimer=setTimeout(()=>{if((halted||!(volume||spellVolume))&&ctx.state==='running')ctx.suspend().catch(()=>{})},95)
    }
 }
 function init(){
   const Audio=window.AudioContext||window.webkitAudioContext;
   if(!Audio)return;
   try{ctx=new Audio({latencyHint:'interactive'})}catch(e){return}
   master=ctx.createGain();master.gain.value=0;
   ambient=ctx.createGain();
   sceneBus=ctx.createGain();sceneBus.gain.value=volume;
   spellBus=ctx.createGain();spellBus.gain.value=spellVolume;
   filter=ctx.createBiquadFilter();filter.type='highpass';filter.frequency.value=44;filter.Q.value=.61;
   limiter=ctx.createDynamicsCompressor();
   limiter.threshold.value=-11;limiter.knee.value=7;limiter.ratio.value=3.6;
   limiter.attack.value=.006;limiter.release.value=.207;
   ambient.connect(sceneBus);sceneBus.connect(filter);spellBus.connect(filter);
   filter.connect(limiter);limiter.connect(master);master.connect(ctx.destination);
   // Warm each layer independently. A map change before warm-up will be picked
   // up by mix() as soon as its loop has been created.
   let queue=[0,2,1,3,'fire','water','dragon','storm','cannon','blast'];
   function warm(){
     const key=queue.shift();
     if(typeof key==='number'){toneBed(key);mix(lastFly,true)}
     else buffer(key,generators[key]);
     if(queue.length)setTimeout(warm,47)
   }
   setTimeout(warm,12)
 }
 function unlock(){
   if(canPlay&&ctx&&ctx.state==='running')return;
   canPlay=true;
   if(!ctx&&(volume||spellVolume))init();
   apply()
 }
 function set(on,spells=on){
   const level=v=>typeof v==='number'?clamp(v):v?1:0;
   const env=level(on),fx=level(spells);
   if(env===volume&&fx===spellVolume)return;
   volume=env;spellVolume=fx;
   if(!spellVolume)duck=0;
   if((volume||spellVolume)&&!ctx&&canPlay)init();
   apply()
 }
 function state(mapId,sky){
   const changed=map!==mapId||weather!==sky;
   map=mapId;weather=sky;
   if(changed){
     nextBird=clock+1.6+2.7*rnd();nextBug=clock+1.3+rnd()*3.8;
     nextBell=clock+13.3+13*rnd();lastWalk=false
   }
   mix(lastFly,true)
 }
 function play(clip,gain=1,pan=0,rate=1,bus=sceneBus){
   if(!ctx||!(bus===spellBus?spellVolume:volume)||halted||voices.size>=12)return;
   const s=ctx.createBufferSource(),amp=ctx.createGain(),loc=ctx.createStereoPanner?.();
   s.buffer=clip;s.playbackRate.value=rate;amp.gain.value=gain;
   s.connect(amp);
   if(loc){loc.pan.value=pan;amp.connect(loc);loc.connect(bus)}else amp.connect(bus);
   voices.set(s,bus);
   s.onended=()=>{voices.delete(s);s.disconnect();amp.disconnect();loc?.disconnect()};
   s.start()
 }
 function update(dt,speed,flying){
   if(!ctx||!canPlay||!(volume||spellVolume)||halted||!(dt>0))return;
   const delta=min(.25,dt),v=max(0,Number(speed)||0);
   clock+=delta;smoothedSpeed+=(min(30,v)-smoothedSpeed)*(1-exp(-7.5*delta));
   if(!volume)return;
   mix(!!flying);
   const walk=!flying&&v>.12,wet=weather==='rain',night=weather==='night';
   if(walk){
      if(!lastWalk)footTimer=.011;
      footTimer-=delta;
      if(footTimer<=0) {
        const soft=wetMaps.includes(map),s=turn((v-.6)/2.7);
        const sample=buffer('s'+Number(soft)+Number(wet)+side,()=>foot(ctx,soft,wet,side));
        play(sample,(.69+.32*s)*(.84+.25*rnd()),(side?.064:-.064),.936+.127*rnd()+.052*s);
        side=1-side;footTimer=max(.245,.551-.184*s-.02*min(5,max(0,v-3.4)))+.024*(rnd()-.5)
      }
   }
   lastWalk=walk;
   if(clock>=nextBird){
     if(!wet&&!night&&!flying&&clock>=duck){
       const i=Math.floor(rnd()*3);
       play(buffer('b'+i,()=>call(ctx,i)),map==='city'?.39:weather==='dusk'?.55:.81,rnd()*1.34-.67,.85+rnd()*.208)
     }
     nextBird=clock+(map==='garden'?4.1:6.92)+8.13*rnd()
   }
   if(clock>=nextBug){
     if((weather==='summer'||night||weather==='dusk')&&!flying&&clock>=duck){
       const i=weather==='summer'?4:3;
       play(buffer('b'+i,()=>call(ctx,i)),map==='city'?.156:.368,rnd()*1.24-.62,.87+rnd()*.163)
     }
     nextBug=clock+5.74+5.74*rnd()
   }
   if(clock>=nextBell){
     if(!wet&&!flying&&(map==='steps'||map==='town')&&clock>=duck)
       play(buffer('bell',generators.bell),.59,.38+rnd()*.29,.94+rnd()*.107);
     nextBell=clock+21.76+rnd()*19.53
   }
 }
 function cast(kind){
   if(!canPlay||!ctx||halted||!spellVolume||!['fire','water','dragon','storm','cannon','blast'].includes(kind))return;
   const v=buffer(kind,generators[kind]);
   play(v,kind==='dragon'?.99:.92,0,1,spellBus);
   duck=max(duck,clock+v.duration-.41);
   mix(lastFly,true)
 }
 return {unlock,set,state,update,cast,
   suspend(){halted=true;apply()},
   resume(){halted=false;apply()}
 };
};
})();

