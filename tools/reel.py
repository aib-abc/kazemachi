"""Clean camera recording. All sound and images come from the application."""
from qa import *
import subprocess
fast='--proof' in sys.argv
W,H,FPS=(800,450,15) if fast else (1920,1080,30)
shots=[
 ('steps',0,3,3.8,'spring',1.84,'walk'),
 ('steps',0,1,3.8,'summer',1.97,'down'),
 ('steps',1,1,4.36,'dusk',.51,'up'),
 ('garden',0,3,4.5,'rain',1.9,'bridge'),
 ('lake',0,1,4.45,'dusk',1,'valley'),
 ('lake',4,3,2.66,'summer',1,'water'),
 ('town',0,3,3.45,'summer',1.32,'home'),
 ('town',1,1,2.32,'summer',1,'tea'),
 ('coast',0,3,4.32,'summer',.99,'train'),
 ('city',0,3,4.6,'dusk',1.25,'fly'),
 ('city',1,3,2.41,'night',1,'fire'),
 ('garden',0,3,2.67,'rain',1,'storm'),
 ('coast',0,3,4.8,'summer',1,'dragon')]
count=sum(round(d*FPS) for _,_,_,d,*rest in shots)
duration=count/FPS
with sync_playwright() as pw:
 b=boot(pw)
 g=load(b,'steps','&pixel=1&clean',W,H)
 g.evaluate('K.frozen=true')
 print('Ready',W,H,count)
 # Re-run the same synth with a fixed audio timeline. The gameplay renderer drives all cues.
 synth=(p/'game/sounds.js').read_text(encoding='utf8').replace('ctx.currentTime','window.atSound').replace("ctx=new Audio({latencyHint:'interactive'})","ctx=window.offlineAudio").replace('s.start()','s.start(window.atSound)').replace('voices.size>=12','false').replace("if(ctx.state==='suspended'||ctx.state==='interrupted')","if(false)").replace('setTimeout(warm,47)','warm()').replace('setTimeout(warm,12)','warm()')
 g.evaluate(synth)
 g.evaluate("""([W,H,FPS,dur,fast])=>{
  window.offlineAudio=new OfflineAudioContext(2,Math.round(dur*44100),44100);
  window.atSound=0;window.aud=kazeSound();aud.unlock();
  window.bytes=chunks=>new Promise(done=>{let reader=new FileReader();reader.onload=()=>done(reader.result.split(',')[1]);reader.readAsDataURL(new Blob(chunks))});
  window.sig=0;window.parts=[];window.dump=async()=>{await enc.flush();let data=await bytes(parts);parts=[];return data};
  if(!fast){
   window.enc=new VideoEncoder({output:data=>{const a=new Uint8Array(data.byteLength);data.copyTo(a);parts.push(a)},error:e=>{console.error(e.message);window.oops=e.message}});
   enc.configure({codec:'avc1.64002a',hardwareAcceleration:'prefer-hardware',width:W,height:H,bitrate:21000000,framerate:FPS,avc:{format:'annexb'},latencyMode:'realtime'})
  }
  const A=K.api,s=K,rad=Math.PI/180,smooth=p=>p*p*(3-2*p);
  window.record=async([map,spot,view,duration,sky,speed,key])=>{
   let frames=Math.round(duration*FPS);
   if(map!==s.id) await A.travel(map,spot);
   A.magic.clear();s.pref.radius=4.43;s.pref.view=view;s.pref.speed=speed;A.go(spot);A.setWeather(sky);aud.state(map,sky);s.keys.clear();
   let z=s.pos.z,x=s.pos.x;const ang=(h,v)=>{s.yaw=h*rad;s.pitch=v*rad};
   if(key==='train')s.t=.15;
   if(key==='dragon'){s.t=10.01;s.pos.z=8.88;s.pos.y=1.801;s.pos.x=.16;ang(-3,6);s.pref.radius=5.24}
   if(key==='valley'){s.pos.z=77.2;s.flying=true;s.pos.y=18.85;s.pos.x=-.37}
   if(key==='down'){s.pos.z=-8.75;s.pos.y=3.645;s.pos.x=-.58}
   if(key==='up'){s.pos.z=-19.43;s.pos.x=-.28}
   if(key==='fly')s.t=27.551;
   if(key==='fire'){s.pos.x=-1.063;s.pref.radius=3.71}
   if(key==='tea'){s.pos.set(1.117,.346,-4.15)}
   let photos=[];
   for(let i=0;i<frames;i++){
    const u=i/frames,e=smooth(u);
    s.keys.clear();s.rise=0;s.drop=0;window.atSound=sig/FPS;
    if(key==='walk'){s.keys.add('KeyW');ang(1.8,-9.72-e*9.65)}
    if(key==='down'){s.keys.add('KeyW');ang(1.58,-24+e*16)}
    if(key==='up'){
      let b=smooth(Math.min(1,u*1.532));
      ang(1.58+b*177.7,-8+e*27.3)
    }
    if(['fire','water','storm'].includes(key)){
      ang(key==='fire'?-42+e*14:key==='storm'?1:11-14*e,key==='water'?1:key==='fire'?4:3);
      if(i===Math.floor(.306*FPS)){A.cast(key);aud.cast(key)}
    }
    if(key==='valley'){s.keys.add('KeyW');ang(-.5+4.5*e,1.32-e*18);if(u>.19&&u<.83)s.rise=.69}
    if(key==='bridge'){ang(.58,-6+e*1.8);s.keys.add('KeyW')}
    if(key==='train'){s.keys.add('KeyW');ang(-5+e*7,-9+e*7)}
    if(key==='home'){ang(0,2.5-6.64*e);s.keys.add('KeyW')}
    if(key==='tea'){ang(-64+44*e,-14+e*7.8)}
    if(key==='fly'){
     if(i===Math.floor(.22*FPS))A.toggleFlight();
     if(i>=Math.floor(.28*FPS))s.keys.add('KeyW');
     ang(4+e*11,2-e*21);
     if(u>.1&&u<.82)s.rise=.68
    }
    if(key==='dragon'){
     ang(-3+6*e,6+2*e);
     if(i===Math.floor(.26*FPS)){A.cast('dragon');aud.cast('dragon')}
    }
    A.step(1/FPS);
    aud.update(1/FPS,s.speed,s.flying);
    if(fast){
     if(i===Math.floor(frames*.43)||i===frames-1)photos.push(gameRenderer.domElement.toDataURL('image/jpeg',.9).split(',')[1]);
    }else{
     let f=new VideoFrame(gameRenderer.domElement,{timestamp:Math.round(sig*1e6/FPS),duration:Math.round(1e6/FPS)});enc.encode(f,{keyFrame:i===0||i%(FPS*2)===0});f.close();
     while(enc.encodeQueueSize>5&&!window.oops)await new Promise(r=>setTimeout(r,4));if(window.oops)throw Error(window.oops)
    }
    sig++;
   }
   return [s.pos.toArray(),fast?photos:await dump()]
  }
 }""",[W,H,FPS,duration,fast])
 dest=p/'tools'/'walk.h264'
 if not fast:f=dest.open('wb')
 for shot in shots:
  t=time.time()
  pos,raw=g.evaluate('v=>record(v)',shot)
  if fast:
   for i,r in enumerate(raw):(p/'tools'/(shot[-1]+str(i)+'.jpg')).write_bytes(base64.b64decode(r))
  else:f.write(base64.b64decode(raw));f.flush()
  print(shot[-1],pos,'%.2fs'%(time.time()-t),flush=True)
 if not fast:f.close()
 samples=g.evaluate("""async()=>{let b=await offlineAudio.startRendering(),a=new Float32Array(b.length*2),L=b.getChannelData(0),R=b.getChannelData(1);for(let i=0;i<b.length;i++){a[2*i]=L[i];a[2*i+1]=R[i]}return await bytes([a])}""")
 audio=p/'tools'/'walk.f32'
 audio.write_bytes(base64.b64decode(samples))
 b.close()
server.shutdown()
if not fast:
 target=p/'风见町 · 实景漫游.mp4'
 subprocess.run(['ffmpeg','-y','-loglevel','error','-r',str(FPS),'-i',str(dest),'-f','f32le','-ar','44100','-ac','2','-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-af','volume=1.05,afade=t=out:st=%.4f:d=1.0'%(duration-1),'-movflags','+faststart',str(target)],check=True)
 print(target,target.stat().st_size)
