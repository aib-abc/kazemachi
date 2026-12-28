// The Tide archive keeps painted texels in display space. Convert to linear
// for the game's HDR pass, or back to sRGB for its direct mobile renderer.
window.tideLight=function(k,s,h,paint,depth,shore,index){
 const T=THREE,{night,evening,rain,haze}=s.api.sky.uniforms,uniforms={night,evening,rain,haze};
 const add=(name,value)=>uniforms[name]={value};
 const tex=(a,n,c,filter)=>{
   const m=new T.DataTexture(a,n,n,c);
   m.minFilter=m.magFilter=filter;m.needsUpdate=true;return m
 };
 for(let [name,m] of Object.entries(paint))add(name,m);
 add('distanceMap',tex(shore,1024,T.RedFormat,T.LinearFilter));
 add('sunDepth',tex(depth,2048,T.RGFormat,T.NearestFilter));
 const wavelets=new Uint8Array(65536),rand=Land.rng(943);
 for(let i=0;i<wavelets.length;i++)wavelets[i]=rand()*256;
 const noise=tex(wavelets,256,T.RedFormat,T.LinearFilter);
 noise.wrapS=noise.wrapT=T.RepeatWrapping;noise.generateMipmaps=true;noise.minFilter=T.LinearMipMapLinearFilter;
 add('noiseMap',noise);add('keyLight',new T.Vector3(...h.sun).normalize());
 add('field',new T.Vector3(...h.lightBox));add('coast',new T.Vector3(...h.coast));
 add('tick',0);add('yawOffset',h.turn);add('chapter',index);
 const a=['','vault','nimbus','spire','nimbus','spire'][index];
 const b=['','nimbus','spire','nimbus','vault','vault'][index];
 add('cloudA',paint[a]);add('cloudB',paint[b]);
 const header=`
 uniform sampler2D sunDepth,distanceMap,noiseMap,cloudA,cloudB;
 uniform float tick,night,evening,rain,yawOffset,chapter;
 uniform vec3 keyLight,field,coast,haze;
 float tideNoise(vec2 p){return texture2D(noiseMap,p/256.).r;}
 float ridge(vec2 p){return tideNoise(p)*.581+.28*tideNoise(p.yx*2.53+.7*p)+.139*tideNoise(p*5.39);}
 vec3 air(vec3 col,float d,float h){
   vec3 c=mix(vec3(.65,.801,.925),vec3(1.,.75,.54),evening);
   c=mix(c,vec3(.594,.686,.77),rain);
   c=mix(c,vec3(.103,.171,.29),night);
   float density=.00113+.0018*rain+.00033*night;
   return mix(col,c,(1.-exp(-max(0.,d-22.)*density))*(1.-.23*smoothstep(50.,250.,h)));
 }
 vec3 timeOfDay(vec3 c){
   c=mix(c,c*vec3(1.19,.86,.71)+vec3(.035,.01,.024),evening);
   c=mix(c,c*vec3(.73,.817,.92)+.022,rain);
   return mix(c,c*vec3(.183,.249,.401)+vec3(.016,.038,.082),night);
 }
 vec3 linearize(vec3 c){return pow(max(vec3(.0),c),vec3(2.18));}
 float occluder(vec2 uv,float h){
   vec2 rg=texture2D(sunDepth,uv).rg;
   float z=dot(rg,vec2(1.,256.))*(255./180.)-10.;
   return smoothstep(-.15,.046,h-z);
 }
 float lightAt(vec3 p,float bias){
   vec2 q=(p.xy-p.z*keyLight.xy/keyLight.z-field.xy)/field.z+.5;
   if(any(greaterThan(abs(q-.5),vec2(.498))))return 1.;
   float h=p.z+bias;
   vec2 f=fract(q*2048.-.5),step0=vec2(1./2048.,0.);
   vec2 st=q-f/2048.;
   return mix(mix(occluder(st,h),occluder(st+step0.xy,h),f.x),
              mix(occluder(st+step0.yx,h),occluder(st+step0.xx,h),f.x),f.y);
 }
 vec3 skyColour(vec3 d){
   float heading=atan(d.x,d.y);
   float u=.573+.31831*heading+yawOffset-.00021*tick;
   if(chapter==3.)u+=.026+.047*sin(heading*2.);
   if(chapter==4.)u-=.044;
   float v=.933-asin(clamp(d.z,-.999,.999))*(chapter==5.?1.59:(chapter==3.?1.87:(chapter==4.?1.71:1.235)));
   float x=fract(u+.5)-.5;
   vec2 uv=vec2(.5+.837*(fract(u)-.5),clamp(v,.003,.997));
   vec3 c=fract(.5*u)<.5?texture2D(cloudA,uv).rgb:texture2D(cloudB,uv).rgb;
   if(abs(x)<.093){
     vec2 l=vec2(.0815+.837*x,uv.y),r=vec2(.9185+.837*x,uv.y);
     float f=smoothstep(-.093,.093,x);
     if(fract(u*.5+.25)<.5)c=mix(texture2D(cloudB,r).rgb,texture2D(cloudA,l).rgb,f);
     else c=mix(texture2D(cloudA,r).rgb,texture2D(cloudB,l).rgb,f);
   }
   c=mix(c,vec3(.17,.37,.656),smoothstep(-.02,.39,-v));
   c=mix(vec3(.723,.832,.921),c,smoothstep(-.026,.085,d.z));
   c=mix(c,c*vec3(1.12,.72,.65)+vec3(.245,.054,.03)*(1.-d.z),evening);
   c=mix(c,vec3(.39,.49,.565)+.32*c,rain);
   float star=step(.991,tideNoise(floor(vec2(heading,d.z)*490.)+.5));
   c=mix(c,c*vec3(.12,.149,.269)+.6*star*smoothstep(.08,.5,d.z),night);
   float s=max(0.,dot(d,keyLight));
   return c+(1.-rain)*vec3(1.,.93,.816)*(.141*pow(s,10.)+.306*pow(s,140.)+.824*smoothstep(.99968,.99996,s));
 }`;
 const skyMaterial=new T.ShaderMaterial({uniforms,side:T.BackSide,depthWrite:false,
   vertexShader:`varying vec3 ray;void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   fragmentShader:header+`
   varying vec3 ray;
   void main(){gl_FragColor=vec4(linearize(skyColour(normalize(vec3(ray.x,-ray.z,ray.y)))),1.);
   #include <colorspace_fragment>
   }`});
 const land=new T.ShaderMaterial({uniforms,side:T.DoubleSide,
   vertexShader:`
   uniform float tick;
   attribute vec3 tint;attribute float ink;
   varying vec3 pos,normalW,base;varying vec2 tileUV;flat varying float kind;
   void main(){
    kind=ink;base=tint*1.68874;tileUV=uv;
    vec3 p=position;
    if(ink==16.||ink==17.){
      float loose=clamp(uv.y,0.,1.);
      p.z+=.24*loose*sin(p.x*1.28+p.y*.93+tick*2.32);
      p.y+=.075*loose*cos(p.z*2.32+tick*1.8);
    }else if(ink>=11.&&ink<=14.)p.x+=.058*cos(2.8*tick+.536*p.x+p.y)*uv.y;
    pos=(modelMatrix*vec4(p,1.)).xyz;
    normalW=mat3(modelMatrix)*normal;
    gl_Position=projectionMatrix*viewMatrix*vec4(pos,1.);
   }`,
   fragmentShader:header+`
   uniform sampler2D surfaces,strata,town,leaves;
   varying vec3 pos,normalW,base;varying vec2 tileUV;flat varying float kind;
   vec3 tile(sampler2D atlas,vec2 st,vec2 slot){
      return textureGrad(atlas,.5*slot+.009+fract(st)*.482,dFdx(st)*.45,dFdy(st)*.45).rgb;
   }
   vec3 cliff(vec3 p,vec3 n,vec2 slot,float size){
      vec3 w=pow(abs(n),vec3(3.));w/=max(.001,w.x+w.y+w.z);
      vec3 a=p/size+.032*sin(p.yzx*.276);
      return tile(strata,vec2(a.y,-a.z)+.079*a.x,slot)*w.x+
             tile(strata,vec2(a.x,-a.z)+.111*a.y,slot)*w.y+
             tile(strata,a.xy+.143*a.z,slot)*w.z;
   }
   void main(){
    vec3 p=vec3(pos.x,-pos.z,pos.y),V=cameraPosition-pos;
    float dist=length(V);
    vec3 N=normalize(normalW);
    if(dot(N,V)<0.)N=-N;
    vec3 n=vec3(N.x,-N.z,N.y);
    vec3 c=base;
    int m=int(kind+.5);
    bool flora=m>=11&&m<=14;
    bool grotto=m==18||m==30;
    if(flora){
      vec4 a=texture2D(leaves,tileUV);if(a.a<.39)discard;c*=a.rgb*1.12;
    }else if(m==1||m==27)c*=tile(town,tileUV,vec2(0.,1.))*vec3(1.06,1.074,1.088);
    else if(m==2)c*=tile(surfaces,tileUV,vec2(1.,0.))*1.16;
    else if(m==3)c*=tile(surfaces,tileUV,vec2(0.))*vec3(1.33,1.264,1.197);
    else if(m==4||m==28||grotto){
      vec3 b=cliff(p,n,grotto?vec2(1.,0.):vec2(0.),grotto?10.:18.);
      c*=b*(grotto?vec3(1.16,1.14,1.2):vec3(1.01,1.03,1.09));
      float g=ridge(p.xy*.14+p.z*.051);
      c*=.87+.26*g;
      if(!grotto)c=mix(c,vec3(.37,.504,.317),smoothstep(.43,.75,g)*smoothstep(.32,.91,n.z)*smoothstep(19.,73.,p.z));
    }else if(m==5){
      vec3 mineral=cliff(p,n,vec2(1.),9.75);
      c*=mix(mineral,tile(surfaces,tileUV,vec2(1.)),.32)*vec3(1.07,1.07,1.06);
    }else if(m==6)c*=tile(town,tileUV,vec2(1.))*1.18;
    else if(m==7||m==8)c*=tile(town,tileUV,vec2(m==7?0.:1.,0.))*1.1;
    else if(m==15)c*=cliff(p,n,vec2(0.,1.),19.)*vec3(.96,1.,1.07);
    else if(m==16||m==17)c*=.94+.085*sin(dot(tileUV,vec2(18.1,6.))+tick);
    float face=dot(n,keyLight),day=clamp(face*.86+.16,0.,1.);
    float sunlit=lightAt(p+n*.145,.099+.132*(1.-abs(face)));
    vec3 ambient=mix(vec3(.419,.463,.528),vec3(.692,.746,.804),n.z*.5+.5);
    if(chapter==5.)ambient*=mix(vec3(.42,.55,.692),vec3(1.),smoothstep(61.,142.,p.y));
    if(flora)day=.46+.54*abs(face);
    if(m==16||m==17)day=.38+.62*abs(face);
    vec3 lit=ambient+vec3(.584,.485,.354)*day*sunlit;
    if(grotto)lit+=vec3(.03,.064,.089);
    if(p.z<6.&&m!=15){
      float pool=pow(1.-abs(sin(p.x*2.3+p.z*3.+tick*2.1)+sin(p.y*3.3+p.z*2.7-tick))*.5,6.);
      lit+=vec3(.059,.244,.28)*pool*(1.-smoothstep(.1,5.5,p.z));
      lit*=.77+.23*smoothstep(-.09,1.26,p.z);
    }
    c=timeOfDay(c*lit);
    if(m==19||m==10)c+=vec3(.74,.366,.122)*(night+.33*evening);
    gl_FragColor=vec4(linearize(air(c,dist,p.z)),1.);
    #include <colorspace_fragment>
   }`});
 const waterMaterial=new T.ShaderMaterial({uniforms,side:T.DoubleSide,
  vertexShader:`
  varying vec3 pos;
  uniform float tick;
  void main(){
    vec3 p=position;
    p.xz+=cameraPosition.xz;
    float w=.073*sin(.67*p.x+.46*p.z+tick*1.68)+.041*sin(1.76*p.z-.65*p.x+tick*2.26)+.019*sin(2.13*p.x+1.1*p.z-tick*2.);
    p.y=w*(1.-smoothstep(70.,199.,length(p.xz-cameraPosition.xz)))-.06;
    pos=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
  }`,
  fragmentShader:header+`
  varying vec3 pos;
  void main(){
   vec3 d=normalize(cameraPosition-pos);
   float farD=distance(pos,cameraPosition);
   vec2 p=vec2(pos.x,-pos.z),st=(p-coast.xy)/coast.z+.5;
   float depth=texture2D(distanceMap,clamp(st,.0,1.)).r;
   depth=max(64.*depth*depth,64.*smoothstep(.47,.50,max(abs(st.x-.5),abs(st.y-.5))));
   float t=tick;
   float shade=lightAt(vec3(p,.03),.09);
   // Deform the swell with two independent wind fields. Suppress the
   // short wavelengths outside their footprint in aerial and horizon views.
   float detail=1.-smoothstep(17.,139.,farD);
   float ripple=1.-smoothstep(67.,315.,farD);
   vec2 gust=vec2(tideNoise(p*.084+vec2(.019,-.041)*t),tideNoise(p.yx*.075+37.-.026*t))-.5;
   vec2 shear=vec2(tideNoise(p*.352+vec2(.032,-.124)*t+gust),tideNoise(p.yx*.257-30.+.064*t))-.5;
   vec2 a=p+3.87*gust+1.31*shear;
   float y=ridge(p*.132-vec2(t,-t)*.3);
   float r=ridge(a*vec2(1.53,3.23)+vec2(-1.,1.12)*t);
   vec4 phase=a.x*vec4(.260,-.886,.328,3.43)+a.y*vec4(.793,.924,-2.15,1.46)-t*vec4(2.86,3.54,4.62,6.05);
   vec4 slope=cos(phase)*vec4(1.,.92,.86,.65*detail);
   vec2 gradient=vec2(dot(slope,vec4(.032,-.072,.019,.108)),dot(slope,vec4(.096,.076,-.124,.047)));
   gradient+=vec2(r-.5,tideNoise(a*3.-t)-.5)*.233*detail;
   float coverage=length(fwidth(p));
   gradient*=mix(.082,.19+.81*ripple,1.-smoothstep(.53,3.7,coverage));
   gradient+=.128*gust+.036*shear;
   vec3 wave=normalize(vec3(-gradient.x,1.,gradient.y));
   float fresnel=.052+.681*pow(clamp(1.-dot(wave,d),0.,1.),3.);
   vec3 reflectDir=reflect(-d,wave);
   float glare=max(.0,dot(vec3(reflectDir.x,-reflectDir.z,reflectDir.y),keyLight));
   float nearWhite=1.-smoothstep(.0,4.,depth);
   float caustic=pow(clamp(1.-abs(gradient.x+gradient.y)*4.5,0.,1.),6.)*(1.-smoothstep(5.,32.,depth))*detail;
   float surf=smoothstep(.35,.88,r+.36*shear.x)*smoothstep(.7,1.04,.85-depth*.127+.27*y+.148*sin(depth*2.35-2.62*t));
   vec3 lagoon=mix(vec3(.126,.736,.737),vec3(.015,.342,.456),smoothstep(.5,25.,depth*(.7+.58*y)));
   lagoon=mix(lagoon,vec3(.027,.209,.398),smoothstep(18.,68.,depth));
   lagoon+=vec3(.19,.127,.057)*nearWhite+vec3(.169,.251,.207)*caustic;
   lagoon*=.715+.46*y+.12*shear.y+.196*(r-.5);
   vec3 sky=mix(vec3(.082,.297,.489),vec3(.823,.885,.937),.085+.833*pow(clamp(1.-reflectDir.y,0.,1.),4.));
   vec3 rgb=mix(lagoon,sky,fresnel)+surf*.596;
   rgb*=mix(vec3(.264,.411,.51),vec3(1.),shade);
   rgb+=vec3(1.,.916,.764)*shade*(.218*pow(glare,24.)+1.57*pow(glare,340.));
   rgb+=vec3(.242,.347,.427)*smoothstep(.746,.936,r+.15*slope.y)*ripple;
   if(chapter==5.)rgb*=mix(vec3(.39,.6,.73),vec3(1.),smoothstep(62.,144.,p.y));
   gl_FragColor=vec4(linearize(air(timeOfDay(rgb),farD,.0)),1.);
   #include <colorspace_fragment>
  }`});
 const water=new T.PlaneGeometry(2,2,172,172);water.rotateX(-Math.PI/2);
 const attr=water.attributes.position;
 const expand=v=>v*(33.+3240.*Math.pow(Math.abs(v),4));
 for(let j=0;j<attr.count;j++)attr.setXYZ(j,expand(attr.getX(j)),0,expand(attr.getZ(j)));
 const ocean=new T.Mesh(water,waterMaterial);ocean.frustumCulled=false;ocean.renderOrder=2;k.root.add(ocean);
 return {land,skyMaterial,clock:uniforms.tick};
};
