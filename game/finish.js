// Bloom, contact shadows, light scattering and film curve from 坂道来信, adapted for the free camera.
window.cinema=(renderer,scene,cam,sky)=>{
const T=THREE,twilight=sky.uniforms.evening,sunScreen={value:new T.Vector3()};
const hdr=renderer.capabilities.isWebGL2&&renderer.extensions.has('EXT_color_buffer_float');
const sceneTarget=new T.WebGLRenderTarget(8,8,{samples:/Android/i.test(navigator.userAgent)?0:Math.min(4,renderer.capabilities.maxSamples),type:hdr?T.HalfFloatType:T.UnsignedByteType,
 colorSpace:hdr?T.LinearSRGBColorSpace:T.SRGBColorSpace,depthTexture:new T.DepthTexture(8,8,T.UnsignedIntType)});
const flatCamera=new T.OrthographicCamera(-1,1,1,-1,0,1);
const quad=new T.PlaneGeometry(2,2);
function planePass(uniforms,fs){
 const o=new T.Mesh(quad,new T.ShaderMaterial({uniforms,depthTest:false,depthWrite:false,
 vertexShader:`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:fs}));
 o.frustumCulled=false;return o
}
const bufferType=hdr?T.HalfFloatType:T.UnsignedByteType;
const softBuffer=()=>new T.WebGLRenderTarget(8,8,{type:bufferType,depthBuffer:false});
const hazeA=softBuffer(),hazeB=softBuffer();
const bloom=planePass({image:{value:sceneTarget.texture},px:{value:new T.Vector2()},threshold:{value:1}},`
 varying vec2 v;uniform sampler2D image;uniform vec2 px;uniform float threshold;
 vec3 bright(vec2 p){
  vec3 c=texture2D(image,p).rgb;
  float y=dot(c,vec3(.299,.587,.114));
  return mix(c,min(c,vec3(2.15))*smoothstep(.44,1.31,y),threshold);
 }
 void main(){
  vec2 a=vec2(px.x,0.),b=vec2(0.,px.y);
  vec3 c=bright(v)*4.;
  c+=2.*(bright(v-a)+bright(v+a)+bright(v-b)+bright(v+b));
  c+=bright(v+a+b)+bright(v+a-b)+bright(v-a-b)+bright(v-a+b);
  gl_FragColor=vec4(c*.0625,1.);
 }`);
function atmosphere(){
 const u=bloom.material.uniforms;
 u.threshold.value=1;u.image.value=sceneTarget.texture;u.px.value.set(1.57/W,1.57/Ht);
 renderer.setRenderTarget(hazeA);renderer.render(bloom,flatCamera);
 u.threshold.value=0;u.image.value=hazeA.texture;u.px.value.set(6.52/W,6.52/Ht);
 renderer.setRenderTarget(hazeB);renderer.render(bloom,flatCamera);
 u.image.value=hazeB.texture;u.px.value.set(13.86/W,13.86/Ht);
 renderer.setRenderTarget(hazeA);renderer.render(bloom,flatCamera)
}
const finalScreen=planePass({
 image:{value:sceneTarget.texture},dep:{value:sceneTarget.depthTexture},px:{value:new T.Vector2()},
 summer:{value:1},afterglow:{value:hazeA.texture},tinydiff:{value:hazeB.texture},
 evening:twilight,lightSpot:sunScreen,ratio:{value:1}
},`
 varying vec2 v;uniform sampler2D image,dep,afterglow,tinydiff;uniform vec2 px;uniform float summer,evening,ratio;
 uniform vec3 lightSpot;
 float z(vec2 xy){return .054/(1.-texture2D(dep,xy).x*.9998971);}
 float contact(vec2 d,float center){
   vec2 delta=(vec2(z(v+d),z(v-d))-center)/center;
   float h=-delta.x-delta.y;
   return smoothstep(.003,.046,h)*(1.-smoothstep(.055,.325,max(abs(delta.x),abs(delta.y))));
 }
 void main(){
  float solarVisibility=0.;
  for(int sx=-1;sx<=1;sx++)for(int sy=-1;sy<=1;sy++)
    solarVisibility+=.1111*smoothstep(50.,168.,z(clamp(lightSpot.xy+vec2(sx,sy)*vec2(.0035,.006),.001,.999)));
  vec3 c=texture2D(image,v).rgb;
  float a=z(v);vec2 dx=vec2(px.x,0.),dy=vec2(0.,px.y);
  float e=max(abs(z(v-dx)+z(v+dx)-2.*a),abs(z(v-dy)+z(v+dy)-2.*a))/a;
  float edge=smoothstep(.03,.27,e)*(1.-smoothstep(14.,59.,a));
  float lum=dot(c,vec3(.299,.587,.114));
  float attenuation=1.-smoothstep(24.,63.,a);
  if(attenuation>.0){
   float amb=0.;
   vec2 r=vec2(1.,0.);
   float radius=clamp(.109/(px.y*a),4.5,23.);
   for(int j=0;j<8;j++){
     amb+=contact(px*r*radius*(.19+float(j)*.127),a);
     r=mat2(.36236,.93204,-.93204,.36236)*r;
   }
   c*=1.-.069*amb*attenuation;
  }
  vec3 glow=.61*texture2D(afterglow,v).rgb+.39*texture2D(tinydiff,v).rgb;
  vec2 ray=(lightSpot.xy-v)*vec2(ratio,1.);
  float r=length(ray);
  float sight=solarVisibility*float(lightSpot.z>0.)*(1.-smoothstep(.03,.46,max(abs(lightSpot.x-.5)-.5,abs(lightSpot.y-.5)-.5)));
  c+=sight*mix(vec3(1.,.891,.666),vec3(1.,.384,.134),evening)*(.021/(r+.035)+.081*exp(-r*5.));
  c+=sight*vec3(1.,.535,.29)*.174*exp(-abs(ray.y)*437.-abs(ray.x)*5.);
  vec2 ghost=(.5-v)*vec2(ratio,1.)+(.5-lightSpot.xy)*vec2(ratio,1.)*.65;
  float ring=length(ghost);
  c+=sight*vec3(.024,.073,.082)*(.4*exp(-ring*22.)+.28*exp(-abs(ring-.061)*313.));
  c+=sight*vec3(.074,.029,.032)*.68*exp(-length(ghost+ray*.33)*41.);
  
  c=mix(vec3(lum),c,1.094);
  c+=glow*mix(vec3(.194,.171,.135),vec3(.29,.223,.19),evening);
  c*=mix(vec3(1.038,1.,1.021),vec3(.982,1.009,1.045),summer);
  c=mix(c,vec3(.018,.05,.074),edge*.126);
  c=max(c,vec3(.00002));
  // Shoulder on bright walls and clouds, with cool lavender in the toe.
  c=pow(1.-exp(-pow(c,vec3(1.155))*1.675),vec3(.498));
  c+=vec3(.02,.023,.05)*(1.-smoothstep(.0,.44,lum));
  c=mix(c,c*vec3(1.025,1.015,1.071),evening);
  // Soft daylight, gold in the whites and a bluer reflected light in stone.
  float paper=smoothstep(.53,1.,dot(c,vec3(.25,.61,.14)));
  vec3 wash=mix(vec3(.025,.041,.055),vec3(.023,.031,.024),evening);
  c+=.69*wash*(1.-paper);
  c+=vec3(.029,.024,.018)*smoothstep(.09,.50,lum)*(1.-paper*.64);
  c+=vec3(.01,.037,.008)*smoothstep(.08,.48,c.b-c.r)*(1.-evening);
  c+=vec3(.038,.008,-.016)*smoothstep(.14,.4,c.r-c.b)*paper;
  c*=1.033-.208*dot(v-.5,v-.5);
  float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  gl_FragColor=vec4(c+(grain-.5)*.010,1.);
 }`);

let W=0,Ht=0;
function changeSize(w,h){
 W=w;Ht=h;cam.aspect=w/h;cam.updateProjectionMatrix();sceneTarget.setSize(w,h);
 hazeA.setSize(Math.ceil(w/4),Math.ceil(h/4));hazeB.setSize(Math.ceil(w/8),Math.ceil(h/8));
 finalScreen.material.uniforms.ratio.value=w/h;finalScreen.material.uniforms.px.value.set(1/w,1/h)
}

return function(displayMode){
 if(!displayMode){renderer.setRenderTarget(null);renderer.render(scene,cam);return}
 let w=renderer.domElement.width,h=renderer.domElement.height;
 if(w!==W||h!==Ht)changeSize(w,h);
 renderer.setRenderTarget(sceneTarget);renderer.render(scene,cam);atmosphere();
 const spot=sunScreen.value.copy(sky.uniforms.sun.value).multiplyScalar(165).add(cam.position).project(cam);
 spot.x=spot.x*.5+.5;spot.y=spot.y*.5+.5;spot.z=spot.z<1&&!sky.uniforms.rain.value&&!sky.uniforms.night.value?1:-1;
 renderer.setRenderTarget(null);renderer.render(finalScreen,flatCamera);
}
};