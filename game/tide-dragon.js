// Copper wyvern, Above the Tide (flight route). Coordinates and the sculpt in
// tide-dragon.bin come from the same 60 Hz source as the film. See tools/tide_dragon.py.
window.tideDragon=async function(root){
 'use strict';
 const T=THREE,data=await realmInflate(await realmBytes('realms/tide-dragon.bin'));
 const bytes=new DataView(data).getUint32(0,true);
 const h=JSON.parse(new TextDecoder().decode(new Uint8Array(data,4,bytes)));
 if(h.version!==1||h.rank%4!==0)throw Error('飞龙模型版本不匹配');
 let p=bytes+4;
 function read(C,n){
  p=(p+3)&~3;
  const a=new C(data,p,n);p+=a.byteLength;return a
 }
 const rows=3601,body=h.body*3;
 const path=read(Float32Array,14*rows),base=read(Float32Array,body);
 const stations=read(Float32Array,h.stations*7),paint=read(Uint8Array,h.count*4);
 const uv=read(Int16Array,h.count*2),modes=read(Int16Array,body*h.rank);
 const weights=read(Int16Array,rows*h.rank),faces=read(Uint16Array,h.triangles*3);
 const image=new Image(),url=URL.createObjectURL(new Blob([new Uint8Array(data,p)],{type:'image/jpeg'}));
 try{image.src=url;await image.decode()}finally{URL.revokeObjectURL(url)}
 const map=new T.Texture(image);
 map.flipY=false;map.anisotropy=2;map.needsUpdate=true;
 const xyz=new Float32Array(h.count*3),color=new Uint8Array(h.count*3),skin=new Uint8Array(h.count);
 for(let i=0;i<h.count;i++){
  skin[i]=paint[4*i+3];
  for(let j=0;j<3;j++)color[3*i+j]=Math.round(paint[4*i+j]**2/255)
 }
 const geom=new T.BufferGeometry(),pos=new T.BufferAttribute(xyz,3).setUsage(T.DynamicDrawUsage);
 geom.setAttribute('position',pos);
 geom.setAttribute('color',new T.BufferAttribute(color,3,true));
 geom.setAttribute('hideType',new T.BufferAttribute(skin,1));
 geom.setAttribute('uv',new T.BufferAttribute(Float32Array.from(uv,x=>x/2000),2));
 geom.setIndex(new T.BufferAttribute(faces,1));
 geom.boundingSphere=new T.Sphere(new T.Vector3(),15);
 const material=new T.MeshPhongMaterial({
   map,vertexColors:true,side:T.DoubleSide,flatShading:true,shininess:31,specular:0x694732
 });
 // Preserve the four atlas quadrants. Derivatives before fract prevent seams
 // when the neck or a wing rib dives across a repeat boundary.
 material.onBeforeCompile=shader=>{
  shader.vertexShader='attribute float hideType; varying float vHide;\n'+shader.vertexShader
    .replace('#include <begin_vertex>','#include <begin_vertex>\nvHide=hideType;');
  shader.fragmentShader='varying float vHide;\n'+shader.fragmentShader
    .replace('#include <map_fragment>',`
      bool sail=abs(vHide-22.)<.5;
      vec2 coord=sail?vec2(.016,.023)+vMapUv*vec2(.956,.951):vMapUv;
      vec2 cell=vec2(sail||vHide>31.5?1.:0.,vHide>30.?1.:0.);
      vec3 ink=textureGrad(map,.5*cell+.007+.486*fract(coord),.486*dFdx(coord),.486*dFdy(coord)).rgb;
      float edge=sin(3.14159265*clamp(vMapUv.y,0.,1.));
      if(sail){
        float u=vMapUv.x,v=vMapUv.y;
        float a=v*(.851+.132*sin(u*4.31))+.052*sin(11.71*u+v)+.027*sin(21.*u+v*4.13);
        float veins=exp(-abs(sin(a*17.63))*11.);
        float thin=exp(-abs(sin(a*91.+3.21*sin(u*13.)))*7.);
        diffuseColor.rgb*=mix(vec3(1.),ink*vec3(1.26,1.68,2.31),.63)
          *(.94+.387*edge-.195*veins-.091*thin-.25*smoothstep(.89,1.,u));
      }else if(vHide>24.5&&vHide<25.5){
        diffuseColor.rgb*=.63+ink*vec3(.78,1.12,1.38);
      }else if(vHide>30.5){
        diffuseColor.rgb*=.39+ink*vec3(.91,1.06,1.23);
      }`)
    .replace('#include <opaque_fragment>',`
      float rim=pow(clamp(1.-abs(dot(normal,normalize(vViewPosition))),0.,1.),3.);
      if(sail){
        float centre=sin(3.14159265*clamp(vMapUv.x,0.,1.));
        outgoingLight+=vec3(1.,.28,.037)*(.061+.33*edge)*(.47+.52*centre+.38*vMapUv.x)
                      +diffuseColor.rgb*vec3(.46,.32,.19);
      }else if(abs(vHide-21.)<.5){
        outgoingLight+=vec3(2.6,1.54,.27);
      }else if(vHide>24.5){
        outgoingLight+=diffuseColor.rgb*vec3(.31,.236,.173);
      }
      outgoingLight+=vec3(.18,.109,.044)*rim;
      #include <opaque_fragment>`)
 };
 const mesh=new T.Mesh(geom,material);
 mesh.name='洞天龙吟 · 赤铜翼龙';root.add(mesh);
 // Each centreline station uses its own phase lag. The paired wings share a
 // rest mesh, but bank and twist asymmetrically under load.
 const N=h.stations,coeff=new Float32Array(8*N),bent=new Float32Array(3*N);
 for(let i=0;i<N;i++){
  const j=i*7,k=i*8,u=Math.min(1,Math.max(0,(stations[j+2]-.23)/8.59));
  const lag=-.84*u**1.33+.23*(stations[j]-.2);
  coeff[k]=u;coeff[k+1]=Math.cos(lag);coeff[k+2]=Math.sin(lag);
  coeff[k+3]=u**1.28;coeff[k+4]=Math.sin(6*u);coeff[k+5]=Math.cos(6*u);
  coeff[k+6]=.15-.124*u;coeff[k+7]=.092+.12*u
 }
 const circles=[];
 for(const [,n] of h.wing)if(!circles[n]){
  circles[n]=Float32Array.from({length:n*2},(_,i)=>Math.cos(Math.floor(i/2)*2*Math.PI/n-(i%2)*Math.PI/2))
 }
 const size=h.size,frame=new Float32Array(14),q=new T.Quaternion(),w=new Float32Array(h.rank);
 function wing(sign,dst){
  const cp=frame[7],sp=frame[8],power=frame[9],bank=frame[10];
  const camber=power*cp;
  for(let i=0;i<N;i++){
    const a=7*i,b=8*i,r=3*i;
    const c=cp*coeff[b+1]-sp*coeff[b+2];
    const fold=Math.max(0,sp*coeff[b+1]+cp*coeff[b+2])*power;
    const angle=coeff[b+6]+power*(.78*c+.146)+sign*(coeff[b+7]*frame[11]-.093*bank)
      -.29*fold*coeff[b]+.075*(coeff[b+4]*frame[12]-coeff[b+5]*frame[13]);
    const y=stations[a+1]-.14+stations[a+3]*camber+stations[a+4]*cp+stations[a+5]*sp;
    const z=stations[a+2]-.24,ca=Math.cos(angle),sa=Math.sin(angle);
    bent[r]=size*(stations[a]-coeff[b+3]*(1.32*fold+.89*camber+.63));
    bent[r+1]=size*(.14+y*ca+z*sa);
    bent[r+2]=size*sign*(.24+z*ca-y*sa)
  }
  let start=0;
  for(let g=0;g<h.wing.length;g++){
    const group=h.wing[g],count=group[0],n=group[1],tiltY=group[2];
    if(n===1){
      let a=start*3;
      for(let j=0;j<3*count;j++)xyz[dst++]=bent[a++]
    }else{
      // Rebuild each spar and talon around the bent tangent with the original
      // ring radius. A stretched planar lattice would collapse on the upstroke.
      const circle=circles[n];
      for(let i=0;i<count;i++){
        const a=(start+i-(i>0?1:0))*3,b=(start+i+(i+1<count?1:0))*3;
        let x=bent[b]-bent[a],y=bent[b+1]-bent[a+1],z=bent[b+2]-bent[a+2];
        const inv=1/Math.max(1e-9,Math.sqrt(x*x+y*y+z*z));x*=inv;y*=inv;z*=inv;
        let ax=tiltY?-z:0,ay=tiltY?0:z,az=tiltY?x:-y;
        const k=1/Math.max(1e-9,Math.sqrt(ax*ax+ay*ay+az*az));ax*=k;ay*=k;az*=k;
        const bx=ay*z-az*y,by=az*x-ax*z,bz=ax*y-ay*x;
        const o=(start+i)*3,radius=stations[(start+i)*7+6]*size;
        for(let j=0;j<2*n;j+=2){
          const u=radius*circle[j],v=radius*circle[j+1];
          xyz[dst++]=bent[o]+u*ax+v*bx;
          xyz[dst++]=bent[o+1]+u*ay+v*by;
          xyz[dst++]=bent[o+2]+u*az+v*bz
        }
      }
    }
    start+=count
  }
  return dst
 }
 function update(seconds){
  const t=((seconds%60+60)%60)*60,f=Math.floor(t),u=t-f,offset=14*f;
  for(let i=0;i<14;i++)frame[i]=path[offset+i]+u*(path[offset+14+i]-path[offset+i]);
  mesh.position.fromArray(frame);
  mesh.quaternion.fromArray(path,offset+3).slerp(q.fromArray(path,offset+17),u);
  const ix=f*h.rank;
  for(let j=0;j<h.rank;j++)w[j]=(weights[ix+j]+u*(weights[ix+h.rank+j]-weights[ix+j]))*h.scale/32767;
  xyz.set(base);
  // Apply four shapes per pass so each vertex stays hot in the mobile cache.
  for(let j=0;j<h.rank;j+=4){
    const a=w[j],b=w[j+1],c=w[j+2],d=w[j+3],start=j*body;
    for(let i=0;i<body;i++){
      const m=start+i;
      xyz[i]+=a*modes[m]+b*modes[m+body]+c*modes[m+2*body]+d*modes[m+3*body]
    }
  }
  wing(1,wing(-1,body));pos.needsUpdate=true
 }
 update(0);
 return update
};

