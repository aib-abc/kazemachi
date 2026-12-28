(() => {
const T=THREE,pi=Math.PI,C=T.Color;
window.atmosphere=function(scene,renderer,camera){
 const sun=new T.DirectionalLight(0xffedcb,2.56),ambient=new T.HemisphereLight(0xc0dfff,0xe5c9cb,1.96);
 scene.add(sun,sun.target,ambient);scene.fog=new T.FogExp2(0xb3d9f4,.0071);
 sun.castShadow=true;renderer.shadowMap.enabled=true;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.type=T.PCFSoftShadowMap;
 const S=/Android/i.test(navigator.userAgent)?1024:1536;sun.shadow.mapSize.set(S,S);sun.shadow.normalBias=.021;sun.shadow.bias=-.000185; 
 Object.assign(sun.shadow.camera,{left:-25,right:25,top:25,bottom:-25,near:.25,far:184});sun.shadow.camera.updateProjectionMatrix();
 let skyTex=new T.TextureLoader().load('cloud.jpg');skyTex.wrapS=T.RepeatWrapping;skyTex.colorSpace=T.SRGBColorSpace;
 const skyU={cloud:{value:skyTex},sun:{value:new T.Vector3()},clock:{value:0},evening:{value:0},night:{value:0},rain:{value:0},haze:{value:scene.fog.color}};
 const material=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:skyU,vertexShader:`
 varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`
 varying vec3 d;uniform sampler2D cloud;uniform vec3 sun,haze;uniform float clock,evening,night,rain;
 float h(vec2 x){return fract(sin(dot(x,vec2(79.43,37.1)))*33921.78);}
 void main(){
  vec3 p=normalize(d);float u=atan(p.x,-p.z)/6.283185+.5+clock*.00051;
  float v=clamp(asin(clamp(p.y,-.995,.995))*.987+.092,.001,.975);
  vec3 c=texture2D(cloud,vec2(u,v)).rgb;
  float a=smoothstep(.01,.045,abs(fract(u+.5)-.5));c=mix(texture2D(cloud,vec2(.056+fract(u+.5)-.5,v)).rgb,c,a);
  c=mix(c,vec3(.024,.105,.42),smoothstep(.68,.98,v));
  float y=max(0.,p.y),r=length(p-sun),s=max(0.,dot(p,sun));
  vec3 day=c*vec3(1.18,1.23,1.37)+vec3(.091,.051,.012)*smoothstep(.37,.78,c.r);
  float lit=smoothstep(.12,.84,c.r);
  vec3 dusk=mix(vec3(1.26,.477,.142),vec3(.343,.142,.378),smoothstep(.01,.42,y));
  dusk=mix(dusk,vec3(.044,.058,.224),smoothstep(.36,.72,y));
  dusk+=vec3(1.41,.44,.19)*lit*max(.18,1.-y);
  vec3 col=mix(day,dusk,evening);
  vec3 dark=vec3(.012,.022,.077)+vec3(.078,.107,.176)*pow(1.-y,5.)+c*vec3(.031,.042,.087);
  vec2 grid=vec2(u,v*.22)*1240.;float star=h(floor(grid));
  dark+=vec3(smoothstep(.988,1.,star)*(1.-smoothstep(.0,.34,length(fract(grid)-.5)))*smoothstep(.07,.3,y));
  col=mix(col,dark,night);
  col+=mix(vec3(1.,.803,.502),vec3(1.,.38,.119),evening)*(.23*pow(s,5.)+1.65*pow(s,124.)+2.4*pow(s,780.))*(1.-night);
  col+=vec3(2.,1.87,1.54)*(1.-smoothstep(.016,.019,r));
  col=mix(col,vec3(.209,.314,.412)+c*.395,rain*.82);
  col=mix(haze,col,smoothstep(-.084,.14,p.y));
  gl_FragColor=vec4(col,1.);
  #include <colorspace_fragment>
 }`});
 const dome=new T.Mesh(new T.SphereGeometry(437,48,30),material);dome.renderOrder=800;dome.frustumCulled=false;scene.add(dome);
 let rng=Land.rng(83839);
 const count=385,snow=new T.InstancedMesh(new T.SphereGeometry(1,6,4),new T.MeshBasicMaterial({color:0xffcee1,side:T.DoubleSide}),count),dummy=new T.Object3D();
 const dust=Array.from({length:count},()=>[rng()*26-13,rng()*16,rng()*26-13,rng()*6.28,rng()*.5+.4]);
 snow.frustumCulled=false;scene.add(snow);
 const nRain=851,coords=new T.BufferAttribute(new Float32Array(nRain*6),3),drops=new T.BufferGeometry();drops.setAttribute('position',coords);
 const lines=new T.LineSegments(drops,new T.LineBasicMaterial({color:0xd3efff,transparent:true,opacity:.38,depthWrite:false}));lines.frustumCulled=false;scene.add(lines);
 let ref=new T.Vector3(1e6,1e6,1e6),current={},hint,weather='spring';
 function set(name,kit,region){
   hint=kit;weather=name;dome.material=region?.skyMaterial||material;
   let E=+(name==='dusk'),N=+(name==='night'),R=+(name==='rain');
   skyU.night.value=N;skyU.evening.value=E;skyU.rain.value=R;
   let col=N?0x26375a:R?0x98b7c4:E?0xffb19a:0xb3dcfa;
   scene.fog.color.setHex(col);scene.fog.density=N?.009:R?.0122:.00745;
   dome.scale.setScalar(camera.far*.93/437);
   if(region?.fog!=null)scene.fog.density=region.fog*(R?1.4:1);
   if(region?.skyColor!=null)scene.fog.color.setHex(region.skyColor);
   skyU.sun.value.set(N?-4:E?6:-10,N?16:E?7.7:18,-15.5).normalize();
   const key=region?.skyMaterial?.uniforms.keyLight?.value;
   if(key)skyU.sun.value.set(key.x,key.z,-key.y).normalize();
   sun.intensity=N?.74:R?.989:E?3.93:3.11;
   sun.color.setHex(N?0x9bbcff:E?0xff9b5c:R?0xe1f1ff:0xffe9bd);
   ambient.color.setHex(N?0x899de9:E?0xa4b6f1:R?0xbddeff:0xb8daff);
   ambient.groundColor.setHex(N?0x986a8b:E?0xe3a9b0:R?0xb2a7a5:0xf4d0b5);ambient.intensity=N?.83:E?1.62:R?1.925:2.02;
   let seen=new Set();
   kit.root.traverse(o=>{let m=o.material;if(!m||seen.has(m)||Array.isArray(m))return;seen.add(m);
    if(m.userData.washi&&m.emissive){m.emissive.setHex(N||E?0xffb253:0x161415);m.emissiveIntensity=N?1.58:1}
    if(m.userData.windows){
      if(!m.userData.patch){m.userData.patch=true;
       m.onBeforeCompile=s=>{Object.assign(s.uniforms,{night:skyU.night,evening:skyU.evening});
        s.fragmentShader='uniform float night,evening;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
        vec2 part=floor(vec2(posTown.x*.627+posTown.z*.627,posTown.y/3.));
        float shade=fract(sin(dot(part,vec2(44.719,29.654))+floor(posTown.x*.039)+floor(posTown.z*.042))*4782.052);
        float glass=smoothstep(.055,.181,diffuseColor.b-diffuseColor.r);
        float reflection=texture2D(paperTex,posTown.xz*.031+posTown.y*vec2(.007,.027)).r;
        float panel=smoothstep(.085,.146,fract(posTown.y/3.))*(1.-smoothstep(.88,.97,fract(posTown.y/3.)));
        outgoingLight+=vec3(1.07,.481,.16)*panel*glass*smoothstep(.59,.71,shade)*(night+evening*.47);
        outgoingLight+=vec3(.041,.077,.105)*glass*reflection*panel*(1.-night);
        outgoingLight*=1.+glass*(shade*.57-.38+reflection*.304);
        #include <opaque_fragment>`)}
      }
    }
   });
   enamel(kit.root,skyU);
   region?.season?.(name==='spring');
   snow.visible=name==='spring'||name==='summer';snow.count=name==='spring'?count:41;snow.material.color.set(name==='spring'?0xffc8dc:0xe3f694);lines.visible=!!R;
   for(let m of kit.waterMats){m.uniforms.light.value=N?.22:E?.74:R?.82:1;m.uniforms.fog.value.copy(scene.fog.color)}
   ref.setScalar(1e6);renderer.shadowMap.needsUpdate=true
 }
 function update(t,pos){
  if(!hint)return;
  dome.position.copy(camera.position);skyU.clock.value=t;
  if(ref.distanceToSquared(pos)>7.84){
   ref.copy(pos);sun.target.position.copy(pos);sun.position.copy(pos).addScaledVector(skyU.sun.value,101);renderer.shadowMap.needsUpdate=true
  }
  for(let m of hint.waterMats)m.uniforms.t.value=t;
  const wrap=(p,c,n)=>p-n*Math.floor((p-c)/n+.5);
  if(snow.visible){
   for(let i=0;i<snow.count;i++){
    let [x,y,z,a,v]=dust[i],phase=t*1.56+a;
    dummy.position.set(wrap(x+.77*t+.427*Math.sin(phase),pos.x,26),wrap(y-v*t+.11*Math.sin(2*phase),pos.y+4,16),wrap(z+.37*Math.cos(a+.577*t),pos.z,26));
    let size=.032*v;dummy.scale.set(size*.67,.003,size*1.28);dummy.rotation.set(t*1.7+a,phase*.71,Math.sin(2*t+a)*1.2);dummy.updateMatrix();snow.setMatrixAt(i,dummy.matrix)
   }snow.instanceMatrix.needsUpdate=true
  }
  if(lines.visible){
   for(let i=0;i<nRain;i++){
    let x=wrap(i*3.517+t*1.58,pos.x,22),y=wrap(i*4.745-t*(11+i%3),pos.y+3,13),z=wrap(i*7.594,pos.z,22);
    if(hint.shelter?.(x,y,z))y=-1000;
    coords.setXYZ(i*2,x,y,z);coords.setXYZ(i*2+1,x-.043,y+.32,z+.006)
   }coords.needsUpdate=true
  }
 }
 return {set,update,uniforms:skyU,sun};
};
})();
