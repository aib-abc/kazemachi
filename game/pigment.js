// Shared pigment, hand-drawn leaf clusters and reflected light for the six districts.
(()=>{
const T=THREE,pi=Math.PI;
let rough;
function pigment(){
 if(rough)return rough;
 let r=Land.rng(3198),n=384,d=new Uint8Array(4*n*n),buf=new Float32Array(n*n);
 for(let scale of [4,8,16,32,64,128,256]){
   let a=Array.from({length:scale*scale},()=>r()-.5),b=scale/n;
   for(let i=0;i<n;i++)for(let j=0;j<n;j++){
     let X=j*b,Y=i*b,x=X|0,y=Y|0,q=X-x,w=Y-y,xx=(x+1)%scale,yy=(y+1)%scale;
     q*=q*(3-2*q);w*=w*(3-2*w);
     buf[i*n+j]+=((a[x+y*scale]*(1-q)+a[xx+y*scale]*q)*(1-w)+(a[x+yy*scale]*(1-q)+a[xx+yy*scale]*q)*w)*Math.pow(4/scale,.43)
   }
 }
 for(let i=0;i<n*n;i++){
   d[i*4]=Math.min(255,Math.max(0,129+buf[i]*163));
   d[i*4+1]=Math.min(255,Math.max(0,117+buf[(i*3)%buf.length]*128+r()*41));d[i*4+2]=r()*255;d[i*4+3]=255
 }
 rough=new T.DataTexture(d,n,n);rough.wrapS=rough.wrapT=T.RepeatWrapping;rough.magFilter=T.LinearFilter;rough.minFilter=T.LinearMipmapLinearFilter;rough.generateMipmaps=true;rough.needsUpdate=true;return rough
}
window.enamel=(root,U)=>{
 let seen=new Set();
 root.traverse(o=>{
  let m=o.material;
  if(!m||seen.has(m)||!m.isMeshLambertMaterial||m.userData.spray||m.transparent||m.userData.toned)return;
  seen.add(m);m.userData.toned=true;
  const leaves=!!m.userData.foliage,glass=!!m.userData.windows,old=m.onBeforeCompile,key=m.customProgramCacheKey();
  m.customProgramCacheKey=()=>key+':paint'+(+leaves)+(+glass);
  m.onBeforeCompile=function(s,r){
   old.call(this,s,r);
   Object.assign(s.uniforms,{paperTex:{value:pigment()},drizzle:U.rain,pm:U.evening,moonlit:U.night,wind:U.clock});
   s.vertexShader='varying vec3 posTown; uniform float wind;\n'+s.vertexShader.replace('#include <project_vertex>',`
    ${leaves?'transformed.x+=.043*sin(wind*1.27+position.x+position.z*.72+position.y*.58)*uv.y;transformed.z+=.029*cos(wind*1.55+position.x+position.y);':''}
    vec4 pt=vec4(transformed,1.);
    #ifdef USE_INSTANCING
     pt=instanceMatrix*pt;
    #endif
    posTown=(modelMatrix*pt).xyz;
    #include <project_vertex>`);
   s.fragmentShader='varying vec3 posTown;uniform sampler2D paperTex;uniform float drizzle,pm,moonlit;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
    vec2 p=posTown.xz+posTown.y*vec2(.37,.85);
    vec3 fibers=texture2D(paperTex,p*.1289).rgb-.5;
    vec3 grit=texture2D(paperTex,p*.613).gbr-.5;
    float w=smoothstep(.7,1.,dot(normal,viewMatrix[1].xyz));
    float scale=1.-smoothstep(17.,95.,length(vViewPosition));
    float detail=(fibers.r*.238+fibers.g*.128+grit.x*.139+grit.y*.155)*scale;
    float lightPatch=smoothstep(.045,.18,fibers.r+fibers.g*.144);
    outgoingLight*=vec3(1.+detail)+vec3(.068,.056,.034)*(lightPatch-.45)*scale;
    outgoingLight*=mix(vec3(.89,.934,.986),vec3(1.045,1.018,1.),smoothstep(-.14,2.35,posTown.y+fibers.r*.19));
    ${leaves?`
      float g=clamp((diffuseColor.g-diffuseColor.r)*4.,0.,1.);
      outgoingLight*=vec3(1.035,1.06,1.)+vec3(.12,.1,.05)*lightPatch;
      outgoingLight+=diffuseColor.rgb*vec3(.12,.128,.135)*(1.-moonlit*.72)*(1.-pm*.4);
      outgoingLight+=vec3(.019,.029,.011)*g*(1.-moonlit*.7);
    `:`
      float wet=drizzle*w*scale*smoothstep(-.18,.18,grit.x*.15+fibers.r)*.33;
      outgoingLight=mix(outgoingLight,vec3(.39,.57,.7)*(1.+grit.x*.13),wet*pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),2.));
    `}
    #include <opaque_fragment>`);
  }
 })
};
window.drawLeaf=(type,r,palette)=>Land.tex(512,512,(c,w,h)=>{
 let bloom=type==='pink';c.translate(w/2,h/2);c.lineJoin='round';c.lineCap='round';
 const draw=[];
 for(let j=0;j<29;j++){
  let a=j*2.399+.43*r(),b=95+r()*116,x=b*Math.sin(a),y=b*Math.cos(a);
  c.strokeStyle=bloom?'#966079':'#70603f';c.lineWidth=1.32;c.beginPath();c.moveTo(0,24);c.quadraticCurveTo(x*.68,y*.34,x,y);c.stroke();
  for(let u=0;u<11;u++){
   let t=.25+u*.074,X=t*x+(r()-.5)*54,Y=t*y+(r()-.5)*49;
   for(let k=0;k<(bloom?3:5);k++){
    let dx=X+(r()-.5)*69,dy=Y+(r()-.5)*51;
    if(Math.hypot(dx,dy)>229)continue;
    draw.push([dx,dy,Math.min(3,Math.max(0,Math.floor(1.41-dy*.0062+r()*2.02-.85))),a+r()*3.14,r()])
   }
  }
 }
 draw.sort((a,b)=>a[2]-b[2]);
 for(let [x,y,v,a,s] of draw){
  c.save();c.translate(x,y);c.rotate(a);let sz=bloom?5+s*9:7+11*s;c.scale(sz,sz);
  c.fillStyle=palette[v];
  if(bloom){
   for(let k=0;k<5;k++){
    c.rotate(pi*.4);c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-.43,.3,-.43,.93,-.12,1);c.lineTo(0,.873);c.lineTo(.12,1);c.bezierCurveTo(.43,.93,.43,.3,0,0);c.fill()
   }
   c.fillStyle='#e45583';c.beginPath();c.arc(0,0,.19,0,pi*2);c.fill();
   c.fillStyle='#fff8c8';c.fillRect(-.036,-.17,.09,.18)
  }else{
   c.beginPath();c.moveTo(0,-1);c.quadraticCurveTo(.79,-.14,0,1);c.quadraticCurveTo(-.74,.16,0,-1);c.fill();
   c.fillStyle='#e7ffc440';c.beginPath();c.moveTo(0,-1);c.quadraticCurveTo(.66,.06,0,1);c.fill()
  }
  c.restore()
 }
});})();
