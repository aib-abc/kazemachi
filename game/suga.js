// Local setting adapted from 坂道来信 and the provided 風の通り道 (https://yotsuya-steps-kaze26.exact-iris-9634.chatgpt.site/).
window.buildSuga=function(scene,renderer){
const T=THREE,V=T.Vector3,PI=Math.PI,Q=PI/4,S=Math.SQRT1_2;
const windowGlass=new T.MeshLambertMaterial({color:0x547588}),lerp=(a,b,t)=>a+(b-a)*t;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
let seed=712;
function rnd(){seed=1664525*seed+1013904223>>>0;return seed/4294967296}
const choose=a=>a[Math.floor(rnd()*a.length)];
function add(g,o,x=0,y=0,z=0,ry=0){g.add(o);o.position.set(x,y,z);o.rotation.y=ry;return o}
function group(g,name,x,y,z,r){let o=add(g,new T.Group(),x,y,z,r);o.name=name;return o}
const world=group(scene,'Suga steps');
const matMap=new Map(), texMap=new Map();
function mat(c,lit=false){if(c.isMaterial)return c;const key=(lit?'L':'M')+c;
 if(!matMap.has(key))matMap.set(key,lit?new T.MeshBasicMaterial({color:c}):new T.MeshLambertMaterial({color:c}));return matMap.get(key)}
const light=c=>mat(c,true), cube=new T.BoxGeometry(1,1,1),rect=new T.PlaneGeometry(1,1);
function geo(g,geom,x,y,z,m){return add(g,new T.Mesh(geom,mat(m)),x,y,z)}
function box(g,x,y,z,w,h,d,m){let o=geo(g,cube,x,y,z,m);o.scale.set(w,h,d);return o}
function plane(g,x,y,z,w,h,m){let o=geo(g,rect,x,y,z,m);o.scale.set(w,h,1);return o}
function ground(g,x,y,z,w,h,m){let o=plane(g,x,y,z,w,h,m);o.rotation.x=-PI*.5;return o}
function tube(g,a,b,r,m,n=10,r2=r){
 let v=new V(...a),u=new V(...b),p=u.clone().lerp(v,.5),o=geo(g,new T.CylinderGeometry(r2,r,u.distanceTo(v),n),p.x,p.y,p.z,m);
 o.quaternion.setFromUnitVectors(new V(0,1,0),u.sub(v).normalize());return o
}
function ball(g,x,y,z,a,b,c,m,n=22){let o=geo(g,new T.SphereGeometry(1,n,Math.ceil(n*.7)),x,y,z,m);o.scale.set(a,b,c);return o}
let plateIndex=0;
function canvasTex(w,h,draw){
 const i=plateIndex++,orig=seed,key='s'+i,plate=window.kazePlates?.[key];
 if(plate&&plate[0]===orig&&plate[2]===w&&plate[3]===h){
   seed=plate[1];const t=new T.Texture(plate[4]);t.needsUpdate=true;t.colorSpace=T.SRGBColorSpace;t.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),4);return t
 }
 const c=document.createElement('canvas'); c.width=w;c.height=h;draw(c.getContext('2d'),w,h);
 let src=c;if(w>1152||h>1152){src=document.createElement("canvas");src.width=w/2;src.height=h/2;src.getContext("2d").drawImage(c,0,0,w/2,h/2)}const t=new T.CanvasTexture(src);t.colorSpace=T.SRGBColorSpace;t.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),4);window.savePlate?.(key,src,orig,seed,w,h);return t
}
function ink(c,str,x,y,size,color,w,weight=900,stroke=0){
 c.save();c.textAlign='center';c.textBaseline='middle';c.fillStyle=color;
 c.font=weight+' '+size+'px "Arial Black","Yu Gothic","Meiryo","Microsoft YaHei",sans-serif';
 c.strokeStyle=color;c.lineWidth=stroke;c.lineJoin='round';if(stroke)c.strokeText(str,x,y,w);c.fillText(str,x,y,w);c.restore()
}
function label(w,h,draw,lit=1,key=''){
 if(key&&texMap.has(key))return texMap.get(key);
 let m=new T.MeshBasicMaterial({map:canvasTex(w,h,draw),color:new T.Color(lit,lit,lit)});
 if(key)texMap.set(key,m);return m
}
function textplate(str,bg,fg,aspect=4,intensity=.95){
 let h=aspect<1?768:184,w=Math.round(h*aspect);
 return label(w,h,(c,w,h)=>{c.fillStyle=bg;c.fillRect(0,0,w,h);
 if(aspect<1)[...str].forEach((ch,i)=>ink(c,ch,w/2,(i+.52)*h/str.length,Math.min(w*.88,h/str.length*.94),fg,w*.9,900,1));
 else ink(c,str,w/2,h*.53,h*.77,fg,w*.91,900,1.7)},intensity,[str,bg,fg,aspect,intensity].join('/'))
}
const soft=canvasTex(128,128,c=>{let gr=c.createRadialGradient(64,64,0,64,64,64);
 for(let [pos,v] of [[0,1],[.09,.81],[.21,.44],[.44,.16],[.73,.042],[1,0]]) gr.addColorStop(pos,'rgba(255,255,255,'+v+')');
 c.fillStyle=gr;c.fillRect(0,0,128,128)});
const bulbs=new Map();
function glow(g,x,y,z,w,h,col,opacity){
 let key=col+'_'+opacity;
 if(!bulbs.has(key))bulbs.set(key,new T.SpriteMaterial({map:soft,depthWrite:false,transparent:true,blending:T.AdditiveBlending,color:col,opacity}));
 let o=add(g,new T.Sprite(bulbs.get(key)),x,y,z);o.scale.set(w,h,1);o.userData.fx=true;return o
}
const smearMap=new Map();
function haze(g,x,y,z,w,h,col,opacity,floor=false,shadow=false){
 const key=[col,opacity,shadow].join();
 if(!smearMap.has(key))smearMap.set(key,new T.MeshBasicMaterial({map:soft,transparent:true,depthWrite:false,blending:shadow?T.NormalBlending:T.AdditiveBlending,color:col,opacity}));
 const o=(floor?ground:plane)(g,x,y,z,w,h,smearMap.get(key));o.userData.fx=true;return o
}
function shine(g,x,y,z,col,power,distance){return add(g,new T.PointLight(col,power,distance,1.65),x,y,z)}
function shade(g,x,z,w,d,y=.157){return haze(g,x,y,z,w,d,0x040310,.88,true,true)}
function crossFace(g,sign,dist,name){return group(g,name,sign*dist*S,0,dist*S,sign*Q)}
const A=1.58, L=16.8, H=24.4, lift=.15, D=A*S;
const wall=(g,side,name)=>group(g,name,side*A,lift,0,side*Q);
function makeBike(i=0) {
    const T=THREE, bike=new T.Group();
    bike.name='City bicycle '+i;
    const flat=(c,e=0)=>new T.MeshLambertMaterial({color:c,emissive:e,side:T.DoubleSide});
    const frame=flat([0x84b5b9,0x88324b,0xe2daac,0x243963,0x637675][i%5],0x09080d);
    const chrome=flat(0xc0c3cb,0x363749), metal=flat(0x727787,0x181823);
    const tire=flat(0x16141a,0x020207), seat=flat(i%2?0x382322:0x1d1921);
    const lamp=flat(0xf6e4b7,0x908678), reflector=flat(0xd61921,0x6a0305);
    const batches=new Map(), V=(x,y,z)=>new T.Vector3(x,y,z), tau=Math.PI*2;
    function quad(m,a,b,c,d){
        if(!batches.has(m)) batches.set(m,[]);
        const p=batches.get(m);
        p.push(a.x,a.y,a.z,b.x,b.y,b.z,c.x,c.y,c.z);
        if(d) p.push(a.x,a.y,a.z,c.x,c.y,c.z,d.x,d.y,d.z);
    }
    function tube(m,r,path,n=5,loop=false){
        const pts=path.map(a=>V(...a)), l=pts.length;
        let prev;
        const rings=pts.map((p,j)=>{
            const a=pts[j===0?(loop?l-1:0):j-1],b=pts[j===l-1?(loop?0:l-1):j+1];
            const t=b.clone().sub(a).normalize();
            const u=(prev|| (Math.abs(t.z)<.96?V(0,0,1):V(1,0,0))).clone();
            u.addScaledVector(t,-u.dot(t));
            if(u.lengthSq()<1e-6) u.crossVectors(t,V(0,1,0));
            u.normalize();
            const v=V().crossVectors(t,u);
            prev=u;
            return Array.from({length:n},(_,k)=>p.clone().addScaledVector(u,r*Math.cos(k*tau/n)).addScaledVector(v,r*Math.sin(k*tau/n)));
        });
        for(let j=0;j<l-(loop?0:1);j++){
            const a=rings[j],b=rings[(j+1)%l];
            for(let k=0;k<n;k++){
                const t=(k+1)%n;
                quad(m,a[k],a[t],b[t],b[k]);
            }
        }
        if(!loop&&n>=5) for(const a of [rings[0],rings[l-1]]) for(let k=2;k<n;k++)quad(m,a[0],a[k-1],a[k]);
    }
    const bar=(m,r,a,b,n=4)=>tube(m,r,[a,b],n);
    const arc=(x,y,r,start,end,count,z=0)=>Array.from({length:count+1},(_,j)=>{
        const t=start+(end-start)*j/count;
        return [x+r*Math.cos(t),y+r*Math.sin(t),z];
    });
    const ring=(m,x,y,r,thick,z,n,seg)=>tube(m,thick,arc(x,y,r,0,tau,n,z).slice(0,n),seg,true);
    for(const x of [-.536,.536]){
        ring(tire,x,.347,.326,.021,0,30,7);
        ring(chrome,x,.347,.299,.011,0,30,4);
        bar(metal,.031,[x,.347,-.072],[x,.347,.072],8);
        for(let j=0;j<18;j++){
            const a=(j/18+i*.024)*tau, s=j%2===0?1:-1;
            bar(metal,.0025,[x,.347,.032*s],[x+.3*Math.cos(a),.347+.3*Math.sin(a),0],3);
        }
        const rear=x<0;
        const points=arc(x,.347,.374,rear?-.022:.845,rear?3.39:3.48,rear?17:13);
        for(let j=1;j<points.length;j++){
            const a=points[j-1],b=points[j];
            quad(frame,V(a[0],a[1],-.033),V(a[0],a[1],.033),V(b[0],b[1],.033),V(b[0],b[1],-.033));
        }
        for(const s of [-1,1]){
            tube(chrome,.0048,points.map(p=>[p[0],p[1],s*.031]),3);
            bar(metal,.0045,[x,.347,s*.052],[x-.368,.39,s*.03],3);
        }
    }
    const h=.857+.012*(i%4);
    // Low frame, split rear triangle and drawn steel fork.
    tube(frame,.023,[[-.106,.296],[-.011,.31],[.108,.37],[.321,.677],[.366,.744]]);
    tube(frame,.014,[[-.153,.46],[.01,.464],[.117,.527],[.33,.815]]);
    bar(frame,.022,[-.106,.296,0],[-.275,.766,0],7);
    bar(chrome,.016,[-.275,.766,0],[-.311,h,0],6);
    bar(frame,.024,[.397,.664,0],[.321,.909,0],7);
    for(const s of [-1,1]){
        tube(frame,.013,[[.536,.347,s*.052],[.488,.39,s*.047],[.397,.667,s*.033],[.386,.695,0]]);
        tube(frame,.011,[[-.249,.7,0],[-.299,.631,s*.046],[-.536,.347,s*.054],[-.239,.324,s*.056],[-.106,.296,0]]);
        bar(chrome,.008,[-.536,.347,s*.06],[-.675,.763,s*.064]);
        bar(metal,.006,[-.536,.347,s*.06],[-.481,.763,s*.064]);
        bar(chrome,.008,[-.812,.759,s*.067],[-.26,.759,s*.067]);
        bar(chrome,.007,[.536,.347,s*.065],[.587,.761,s*.083]);
    }
    // Saddle with rounded shoulders.
    const outline=[[-.431,-.061],[-.397,-.097],[-.319,-.091],[-.242,-.047],[-.162,-.027],[-.153,0],[-.162,.027],[-.242,.047],[-.319,.091],[-.397,.097],[-.431,.061]];
    outline.forEach(([x,z],j)=>{
        const [a,b]=outline[(j+1)%outline.length];
        quad(seat,V(x,h,z),V(a,h,b),V(a,h+.05,b),V(x,h+.05,z));
        quad(seat,V(x,h+.05,z),V(a,h+.05,b),V(-.324,h+.07,0));
    });
    for(let j=0;j<5;j++)bar(chrome,.006,[-.79+.108*j,.76,-.066],[-.79+.108*j,.76,.066]);
    bar(reflector,.026,[-.912,.408,0],[-.935,.408,0],7);
    // Chain guard, cranks and pedals.
    for(const p of [.032,-.039])bar(metal,.009,[-.536,.347+p,.063],[-.106,.296+2*p,.063]);
    bar(frame,.09,[-.106,.296,.054],[-.106,.296,.079],14);
    ring(chrome,-.106,.296,.068,.008,.08,14,4);
    for(const s of [-1,1]){
        const x=-.106+s*.095,y=.296+s*.119;
        bar(chrome,.013,[-.106,.296,s*.089],[x,y,s*.089]);
        bar(tire,.022,[x,y,s*.089],[x,y,s*.194],5);
    }
    tube(metal,.009,[[-.46,.336,.055],[-.621,.018,.22],[-.682,.018,.22]]);
    // Swept-back grips, headlamp and brake cable.
    const rise=1.031+.014*(i%3);
    tube(chrome,.016,[[.337,.87,0],[.288,rise,0],[.346,rise,0]]);
    for(const s of [-1,1]){
        const end=[.154,rise+.087,s*.291];
        tube(chrome,.012,[[.346,rise,0],[.352,rise,s*.106],[.328,rise+.053,s*.193],[.241,rise+.077,s*.271],end]);
        bar(seat,.019,[.26,rise+.074,s*.26],end,6);
        bar(chrome,.006,[.283,rise+.077,s*.242],[.21,rise+.046,s*.316]);
        tube(tire,.0035,[[.286,rise+.062,s*.237],[.399,.977,s*.175],[.427,.856,s*.096],[.396,.72,s*.043]],3);
    }
    bar(metal,.048,[.435,.69,.093],[.496,.69,.093],7);
    bar(lamp,.04,[.496,.69,.093],[.512,.69,.093],7);
    // Wire front basket, flared rim and a metal base.
    const p=(u,v,t)=>[.599+u*(.114+.045*t),.773+.239*t,v*(.128+.052*t)];
    const basket=i%2?metal:chrome;
    for(const t of [0,.45,1]) tube(basket,t===1?.008:.004,[p(-1,-1,t),p(1,-1,t),p(1,1,t),p(-1,1,t)],4,true);
    for(const s of [-1,1])for(let j=0;j<6;j++){
        const u=-1+j/3;
        bar(basket,.0038,p(s,u,0),p(s,u,1),3);
        bar(basket,.0038,p(-u,s,0),p(-u,s,1),3);
    }
    quad(metal,V(...p(-1,-1,0)),V(...p(1,-1,0)),V(...p(1,1,0)),V(...p(-1,1,0)));
    bar(metal,.01,[.345,.848,0],[.493,.866,0]);
    for(const [mat,pos] of batches){
        const geo=new T.BufferGeometry();
        geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
        geo.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(pos.length*2/3),2));
        geo.translate(0,-.002424532,0);
        geo.computeVertexNormals();
        bike.add(new T.Mesh(geo,mat));
    }
    return bike;
}

// Street-side poles and bundled service lines. All dimensions are in metres.
function addPoles(g){
  const net=group(g,'須賀町 · Utility lines',0,0,0,0);
  const zinc=0x89928f, bracket=0x697370, shadow=0x454d4b, porcelain=0xc0c8bd;
  const wire=0x343a40, grey=0x53595a, cable=0x262c32, ceramic=0x83978d;
  const blue=0x245176;
  const matTex=(w,h,draw)=>new T.MeshLambertMaterial({map:canvasTex(w,h,draw)});
  const warning=matTex(256,96,(c,w,h)=>{
    c.fillStyle='#292d2e';c.fillRect(0,0,w,h);c.fillStyle='#e4b847';
    for(let x=-160;x<300;x+=64){
      c.beginPath();c.moveTo(x,0);c.lineTo(x+32,0);c.lineTo(x+94,h);c.lineTo(x+62,h);c.fill();
    }
  });
  function plate(no){
    return matTex(160,640,(c,w,h)=>{
      c.fillStyle='#e1e8e1';c.fillRect(0,0,w,h);
      c.fillStyle='#124976';c.fillRect(5,5,w-10,h-10);
      ink(c,'新宿区',80,43,43,'#e3ede8',129);
      c.fillStyle='#d3dfdf';c.fillRect(15,76,130,3);
      [...'須賀町'].forEach((ch,j)=>ink(c,ch,80,152+j*119,103,'#f6f7e9',133));
      ink(c,'SUGACHO',80,476,30,'#e0edef',132,700);
      c.fillStyle='#d3dfdf';c.fillRect(15,506,130,3);
      ink(c,String(no),80,568,93,'#f4f4e7',120);
    });
  }
  const addresses=[plate(5),plate(6)];
  const cylinder=(p,x,y,z,r,h,m,n=9,rt=r)=>tube(p,[x,y-h/2,z],[x,y+h/2,z],r,m,n,rt);
  const curve=(p,path,r=.014,m=wire,n=9)=>{
    let spline=new T.CatmullRomCurve3(path.map(a=>new V(...a)));
    return geo(p,new T.TubeGeometry(spline,n,r,4,false),0,0,0,m);
  };
  // A parabolic span interpolates between supports set at different levels.
  function span(a,b,drop,r=.014,m=wire,n=14){
    const A=new V(...a),B=new V(...b),control=A.clone().lerp(B,.5);
    control.y-=drop*2;
    return geo(net,new T.TubeGeometry(new T.QuadraticBezierCurve3(A,control,B),n,r,4,false),0,0,0,m);
  }
  const poles=[
    // x, z, height, length of the inward-facing upper arm
    [-2.16,-17.72,12.05,1.68],
    [ 2.13,-20.92, 7.96, .64],
    [-2.19,-31.65,11.28,1.52],
    [ 2.15,-38.52, 8.41, .72],
    [-2.12,-48.94,10.75,1.55]
  ].map(([x,z,h,reach],i)=>({
    p:group(net,'Pole '+(i+1),x,0,z,0),x,z,h,reach,
    s:x<0?1:-1,tall:x<0,near:i<2,index:i
  }));
  function insulator(p,x,y,z,small=false){
    cylinder(p,x,y+.105,z,.028,.21,bracket,6);
    for(let j=0;j<(small?2:3);j++) cylinder(p,x,y+.062+j*.046,z,.071,.032,j===0?ceramic:porcelain,7,.043);
    cylinder(p,x,y+.196,z,.043,.047,ceramic,7);
    cylinder(p,x,y+.222,z,.04,.013,shadow,6);
  }
  function transformer(P,side){
    const {p,s,h}=P,x=.39*s,y=h-3.34,z=side*.245;
    box(p,x*.74,y-.026,z,.75,.097,.175,bracket);
    tube(p,[0,y-.56,z*.6],[x*1.4,y-.06,z],.024,zinc,5);
    cylinder(p,x,y+.387,z,.237,.75,0x8a928e,15);
    for(let t of [.051,.127,.658,.749])cylinder(p,x,y+t,z,.249,.035,t<.14?bracket:zinc,15);
    cylinder(p,x,y+.772,z,.259,.031,0xafb6ac,15);
    cylinder(p,x,y+.795,z,.212,.027,0x989e97,12,.18);
    for(let j=-1;j<=1;j+=2){
      insulator(p,x+j*.102,y+.797,z,true);
      curve(p,[[x+j*.102,y+1.018,z],[x+j*.136,y+1.247,z+.05],[x*.72,y+1.356,z+j*.103],[.165*s,y+1.65,z]],.011,cable,8);
    }
    for(let j=-2;j<=2;j++)box(p,x+s*.236,y+.38,z+j*.053,.053,.442,.016,bracket);
    box(p,x,y+.468,z+side*.24,.17,.111,.017,0xc8cec6);
    box(p,x,y+.481,z+side*.251,.141,.025,.01,blue);
    cylinder(p,x-.13*s,y+.3,z+side*.213,.028,.285,zinc,6);
  }
  for(const P of poles){
    const {p,h,near,tall,s,reach,index}=P;
    const foot=tall?.18:.149,cap=tall?.105:.09;
    const radius=y=>foot+(cap-foot)*y/h;
    const collar=(y,m=bracket,width=.044)=>cylinder(p,0,y,0,radius(y)+.012,width,m,11);
    cylinder(p,0,h*.5,0,foot,h,index%3===0?0xaaa99f:0xb5b5aa,13,cap);
    cylinder(p,0,.11,0,foot+.015,.212,0x87857d,12);
    cylinder(p,0,h-.046,0,cap+.004,.089,0x858781,11);
    for(let y of [.34,1.08,1.61,2.46,h-3.45,h-2.39,h-1.64,h-.46])collar(y);
    if(near||index===2){
      cylinder(p,0,.751,0,radius(.72)+.008,.253,warning,14);
      const mount=group(p,'Address',0,0,0,s*.24);
      box(mount,0,2.025,foot+.023,.253,.972,.041,bracket);
      plane(mount,0,2.025,foot+.046,.236,.95,addresses[index%2]);
      box(mount,0,1.32,foot+.008,.198,.296,.021,0xd4d1c1);
      for(let j=0;j<4;j++)box(mount,0,1.39-j*.035,foot+.02,.153,.018,.011,j===0?0xb64230:0x788581);
      tube(p,[-s*foot,.16,.071],[-s*radius(h-3.14),h-3.14,.08],.019,0x717471,5);
      for(let j=0;j<10;j++){
        const a=j%2?1:-1,y=3.1+j*.403;
        if(y>h-1.08)break;
        tube(p,[a*.083,y,-.015],[a*(radius(y)+.112),y,-.017],.012,bracket,5);
      }
    }
    const top=h-.468,end=s*reach;
    box(p,end*.428,top,-.124,reach+.37,.093,.093,zinc);
    box(p,end*.428,top+.044,-.124,reach+.38,.015,.119,0xb1b6af);
    tube(p,[0,top-.79,-.09],[end*.806,top-.051,-.124],.023,bracket,5);
    collar(top-.766);
    const pins=tall?[-.254,reach*.403,reach-.122]:[-.152*s,end*.823];
    P.pins=pins.map(x=>{
      insulator(p,x,top+.047,-.124,!tall);
      return [P.x+x,top+.275,P.z-.124];
    });
    const low=tall?h-1.618:h-1.085;
    box(p,.339*s,low,.126,tall?1.357:1.012,.077,.081,bracket);
    tube(p,[0,low-.449,.109],[.706*s,low-.031,.126],.018,zinc,5);
    collar(low,zinc,.082);
    P.secondary=[.216,.558,.795].map((d,j)=>{
      let a=s*d;
      cylinder(p,a,low+.079,.126,.036,.122,ceramic,6);
      cylinder(p,a,low+.128,.126,.044,.032,porcelain,6);
      if(near)curve(p,[[a,low+.156,.126],[a+.045,low-.281,.27],[a*.6,low-.507,.3],[.14*s,low-.694,.049+j*.052]],.0115,wire,7);
      return [P.x+a,low+.161,P.z+.126];
    });
    if(tall&&index!==4){
      transformer(P,index===0?-1:1);
      if(!index) {
        box(p,-.219,h-2.81,.118,.234,.492,.192,0x909690);
        box(p,-.219,h-2.81,.224,.204,.452,.022,0xb2b6ab);
        box(p,-.217,h-2.724,.239,.095,.038,.008,0x4e5955);
        curve(p,[[-.22,h-3.04,.15],[-.204,h-3.57,.143],[.13,h-3.745,.19],[.292,h-3.271,.076]],.017,cable,11);
      }
    }
    const line=tall?h-4.15:h-2.095;
    collar(line,zinc,.118);collar(line-.431,zinc,.072);
    box(p,.267*s,line,.085,.849,.078,.115,bracket);
    box(p,.289*s,line-.285,.13,.215,.459,.205,0x888e87);
    box(p,.289*s,line-.28,.235,.19,.392,.029,0xa4aba4);
    P.bus=[P.x+.533*s,line+.046,P.z+.083];
    cylinder(p,.533*s,line+.026,.083,.053,.099,shadow,8);
    for(let j=0;j<(near?3:1);j++){
      const z=.131+j*.061;
      curve(p,[[.56*s,line+.054,.093],[.763*s,line-.23,z],[.574*s,line-.604-j*.061,z],[.39*s,line-.489,z],[.44*s,line-.266,z],[.615*s,line-.321,z],[.529*s,line-.594,z],[.31*s,line-.592,z],[.269*s,line-.471,.175]],j===0?.022:.012,j===0?cable:grey,18);
    }
    if(near){
      const x=.7*s;
      tube(p,[.557*s,line+.078,-.417],[.557*s,line+.078,-.034],.062,cable,8);
      curve(p,[[.585*s,line,-.32],[x,line-.209,-.301],[x,line-.338,-.142],[.57*s,line-.31,.101]],.016,grey,9);
    }
  }
  const [left,right,mid,far,back]=poles;
  function connect(a,b){
    for(let j=0;j<a.pins.length;j++)span(a.pins[j],b.pins[j],.28+j*.056,.0135,wire);
    for(let j=0;j<2;j++)span(a.secondary[j],b.secondary[j],.373+j*.096,.012,grey);
    span(a.bus,b.bus,.535,.027,cable);
    const shift=p=>[p[0]-.142,p[1]-.108,p[2]-.024];
    span(shift(a.bus),shift(b.bus),.62,.014,wire);
  }
  connect(left,mid);connect(mid,back);connect(right,far);
  // Wires catch the sky above the stairway. A single bundled cable is
  // accompanied by a fine support strand and two separated conductors.
  tube(net,[-2.12,7.58,5.61],[-2.12,14.47,5.61],.119,zinc,12,.078);
  box(net,-1.88,14.09,5.61,1.967,.079,.094,bracket);
  for(const [origin,x,sag,r,c] of [[left.secondary[1],-1.856,.777,.032,cable],[left.secondary[1],-1.756,.867,.0125,grey],[left.pins[1],-1.46,.55,.0135,wire],[left.pins[2],-1.047,.629,.014,wire]]){
   const end=[x,14.271,5.61];
   tube(net,[x,14.084,5.61],end,.039,porcelain,8);
   span(origin,end,sag,r,c,28);span(end,[x-.86,15.74,23],.79,r,c,20)
  }
  // Service loops that traverse the alley and enter nearby homes.
  for(const [j,offset] of [[0,.32],[1,.39],[2,.464]]){
    span([left.bus[0]-.14+j*.056,left.bus[1]-offset,left.bus[2]],
         right.pins[j%2],.43+.062*j,.012,grey,12);
  }
  // Galvanized service mast tied to the first gable.
  tube(net,[3.011,4.59,-15.59],[3.011,7.268,-15.59],.035,zinc,7);
  for(let y of [4.671,5.075])box(net,3.011,y,-15.719,.105,.064,.316,bracket);
  for(let y of [6.941,7.189])cylinder(net,3.011,y,-15.59,.061,.127,ceramic,7);
  span(left.bus,[3.011,7.189,-15.59],.586,.0155,wire);
  span(left.bus,[3.011,6.941,-15.59],.619,.012,grey);
  span(right.bus,[-2.912,4.876,-19.24],.312,.016,wire);
  span(mid.bus,[2.94,4.46,-27.83],.424,.013,wire);
  span(mid.secondary[0],far.pins[1],.501,.014,grey);
  span(back.bus,[-3.14,4.612,-49.22],.257,.017,grey);
  for(const [p,x,z,y] of [[right,2.615,-17.31,5.216],[left,-2.618,-16.29,4.763],[far,2.879,-34.91,5.479],[back,-2.651,-44.78,4.674]]){
    const start=p.bus,end=[x,y,z];
    span(start,end,.345,.019,grey,10);
    const dx=x>0?-.11:.11;
    box(net,x,y-.054,z,.119,.261,.127,zinc);
    curve(net,[end,[x+dx,y-.229,z],[x+dx,y-.534,z+.107],[x,y-.471,z+.25],[x-dx,y-.141,z+.199]],.016,wire,8);
  }
}

// The alley has an open sightline all the way down to the next crossing.
function addLaneHouses(g) {
  const white=0xf5f3e7, silver=0xb7b6af, steel=0x717983, dark=0x404758, trim=0xe3dfcc;
  const cd=(color,scale)=>new T.Color(color).multiplyScalar(scale).getHex();
  function vent(o,x,y,z,w=.55,h=.35) {
    box(o,x,y,z+.018,w,h,.048,silver);
    box(o,x,y,z+.049,w-.056,h-.052,.018,dark);
    for(let n=1;n<6;n++) box(o,x,y-h*.5+h*n/6,z+.072,w-.06,.025,.049,trim);
  }
  function pane(o,x,y,w,h,paint,kind=0,near=true) {
    const r=w/2,b=h/2;
    box(o,x,y,.036,w+.13,h+.14,.117,cd(paint,.68));
    box(o,x,y,.1,w+.031,h+.024,.058,paint);
    const col=[0x546778,0x385366,0x566375,0x77878a][kind%4];
    box(o,x,y,.132,w-.075,h-.076,.021,windowGlass);
    box(o,x,y+h*.28,.145,w-.08,h*.32,.012,windowGlass);
    if (near && h>.85) for (let side of [-1,1]) {
      const a=x+side*(r-w*.113);
      box(o,a,y,.152,w*.152,h-.088,.01,kind%2?0x8e9da7:0xc5beb0);
      box(o,a+side*w*.023,y,.161,w*.025,h-.104,.009,kind%2?0x798c9d:0xa6a49e);
      if (kind%3===0) box(o,a-side*w*.078,y-b*.19,.16,.025,h*.69,.015,0xd6d0bc);
    }
    const parts=w>2.25?4:2;
    for(let p=1;p<parts;p++) box(o,x-r+p*w/parts,y,.174,.046,h,.045,paint);
    if (h>1.28) box(o,x,y-h*.104,.177,w,.042,.04,paint);
    box(o,x,y-b-.047,.113,w+.165,.056,.193,cd(paint,.81));
    box(o,x,y+b+.052,.116,w+.167,.055,.213,paint);
    if(kind===4 && near) {
      const sx=x+r-w*.195;
      box(o,sx,y,.215,.392*w,h+.01,.085,0xa6a092);
      for(let j=0;j<13;j++) box(o,sx,y-b+(j+.5)*h/13,.263,.39*w,h/13-.012,.015,trim);
    }
  }
  function balcony(o,x,y,w,base,rail,slab,deep) {
    const d=deep?.817:.386;
    box(o,x,y,.5*d,w,.162,d,base);
    box(o,x,y-.071,d-.03,w+.023,.043,.111,cd(base,.68));
    const h=deep?.932:.651;
    if(slab) {
      box(o,x,y+h*.404,d-.05,w,.675*h,.117,base);
      box(o,x,y+h*.742,d-.05,w+.023,.044,.139,trim);
    }
    const n=Math.round(w/(slab?.48:.151)), y0=slab?h*.721:.066;
    for(let j=0;j<=n;j++) {
      let size=(j===0||j===n||j%5===0)?.042:.022;
      box(o,x-w/2+.036+j*(w-.072)/n,y+(y0+h)*.5,d-.042,size,h-y0,size,rail);
    }
    box(o,x,y+h,d-.042,w,.059,.069,rail);
    for(let s of [-1,1]) {
      box(o,x+s*(w/2-.037),y+h,.5*d,.056,.058,d,rail);
      if(slab) box(o,x+s*(w/2-.052),y+h*.405,d*.5,.107,.681*h,d,base);
      else if(deep) for(let j=1;j<=4;j++) box(o,x+s*(w/2-.037),y+h*.5,j*.155,.034,h,.032,rail);
      if(deep) {
        box(o,x+s*w*.365,y-.179,.29,.088,.19,.57,cd(base,.76));
        box(o,x+s*w*.365,y+.606,.225,.067,1.22,.073,rail);
      }
    }
    if(deep) box(o,x,y+1.198,.225,w*.81,.033,.041,silver);
  }
  function drain(o,x,h,reach,c) {
    tube(o,[x,.07,.109],[x,h-.431,.109],.045,c,7);
    tube(o,[x,h-.44,.109],[x,h-.23,reach],.046,c,7);
    tube(o,[x,h-.238,reach],[x,h-.047,reach],.047,c,7);
    for(let y=.24;y<h-.38;y+=1.47) box(o,x,y,.084,.103,.043,.148,cd(c,.596));
  }
  function ac(o,x,y) {
    box(o,x,y,.233,.901,.573,.401,0xe8e3cf);
    box(o,x+.317,y,.441,.021,.538,.012,silver);
    box(o,x+.357,y+.153,.446,.111,.037,.022,steel);
    tube(o,[x-.087,y,.424],[x-.087,y,.448],.239,steel,16);
    tube(o,[x-.087,y,.448],[x-.087,y,.462],.078,silver,8);
    for(let j=-4;j<=4;j++) {
      const r=.052*j, d=2*Math.sqrt(.239*.239-r*r);
      box(o,x-.087+r,y,.467,.017,d,.024,trim);
    }
    for(let j=-4;j<=4;j++){
      const r=.048*j,d=2*Math.sqrt(.239*.239-r*r);
      box(o,x-.087,y+r,.473,d,.011,.012,silver)
    }
    for(let s of [-1,1]) box(o,x+s*.326,y-.331,.208,.08,.11,.496,steel);
    tube(o,[x+.474,y+.17,.126],[x+.474,y+.511,.126],.034,trim,6);
    tube(o,[x+.474,y+.501,.126],[x+.47,y+.59,.017],.034,trim,6);
  }
  function frontDoor(o,x,c,number) {
    box(o,x,1.223,.052,1.121,2.293,.138,0x534948);
    box(o,x,1.23,.127,.953,2.11,.06,c);
    for(let j=-1;j<=1;j++) box(o,x-.21+j*.137,1.396,.163,.075,1.478,.017,0x455467);
    box(o,x+.359,1.166,.207,.037,.472,.049,silver);
    box(o,x,.124,.283,1.476,.233,.584,0xada498);
    box(o,x,.059,.595,1.65,.111,.252,0xbeb7aa);
    box(o,x,2.58,.316,1.898,.108,.741,steel).rotation.x=.109;
    box(o,x,2.506,.67,1.917,.08,.059,trim);
    box(o,x+.769,1.462,.056,.289,.124,.062,0x57585d);
    box(o,x+.769,1.46,.094,.177,.028,.008,trim);
    box(o,x+.765,1.212,.077,.11,.155,.125,silver);
    box(o,x-.733,1.165,.138,.344,.37,.239,number%2?0x854039:0x8e8c86);
    box(o,x-.733,1.241,.268,.296,.038,.03,dark);
  }
  function antenna(o,x,y,z) {
    const spike=group(o,'UHF',x,y,z,.75);
    tube(spike,[0,0,0],[0,1.537,0],.019,steel,5);
    for (let s of [-1,1]) tube(spike,[0,.484,0],[0,-.122,s*.518],.012,steel,4);
    box(spike,.288,1.435,0,1.655,.027,.027,silver);
    for(let j=0;j<8;j++) box(spike,-.455+j*.218,1.453,0,.017,.025,.747-j*.059,silver);
  }
  function rooftop(o,w,d,h,c,paint,style,detail) {
    if(style==='flat'||style==='solar') {
      box(o,0,h+.058,0,w+.216,.156,d+.187,cd(c,.7));
      box(o,0,h+.158,0,w+.24,.063,d+.226,trim);
      box(o,0,h+.189,0,w-.145,.014,d-.16,0x88878a);
      const guard=style==='flat'?.61:.238;
      for(let s of [-1,1]) {
        box(o,s*(w/2-.088),h+.17+guard/2,0,.151,guard,d,c);
        box(o,s*(w/2-.088),h+.17+guard,0,.196,.056,d+.067,paint);
        box(o,0,h+.17+guard/2,s*(d/2-.071),w,guard,.134,c);
        box(o,0,h+.17+guard,s*(d/2-.071),w+.085,.056,.197,paint);
      }
      if(style==='solar') {
        const rack=group(o,'Solar panels',-.17,h+.511,d/2-1.418,0);
        rack.rotation.x=.291;
        const rw=w-.928;
        box(rack,0,0,0,rw,.086,1.617,steel);
        box(rack,0,.056,0,rw-.043,.031,1.557,0x31436b);
        for(let j=0;j<=19;j++) box(rack,-rw/2+j*rw/19,.074,0,j%4===0?.025:.009,.018,1.608,silver);
        for(let j=0;j<=6;j++) box(rack,0,.078,-.78+j*.261,rw,.017,j%3===0?.028:.01,silver);
        for(let s of [-1,1]) box(o,s*rw*.382,h+.478,d/2-2.011,.067,.519,.073,steel);
      } else {
        const co=group(o,'Penthouse',.266*w,h+.194,-.19*d,0);
        box(co,0,.578,0,1.65,1.14,1.894,cd(c,.914));
        box(co,0,1.172,0,1.765,.103,2.053,paint);
        box(co,0,.658,.97,.678,.367,.081,steel);
      }
      if(detail) antenna(o,-w*.293,h+.2,-d*.364);
      return;
    }
    const ceramic=style==='tile', rise=ceramic?1.246:.872;
    const top=h+rise, b=w/2+.285, depth=d+.509;
    const a=Math.atan2(rise,w/2),len=b/Math.cos(a),ey=top-len*Math.sin(a);
    const shape=new T.Shape();
    shape.moveTo(-w/2,0);shape.lineTo(w/2,0);shape.lineTo(0,rise);shape.closePath();
    geo(o,new T.ExtrudeGeometry(shape,{steps:1,depth:d,bevelEnabled:false}),0,h-.006,-d/2,c);
    if(detail) vent(o,0,h+rise*.315,d/2,.576,.232);
    for(let s of [-1,1]) {
      const pitch=group(o,'Roof pitch',s*b/2,(top+ey)/2,0,0);
      pitch.rotation.z=-s*a;
      box(pitch,0,.045,0,len+.06,.123,depth,paint);
      box(pitch,0,-.042,0,len,.076,depth-.089,cd(trim,.87));
      for(let end of [-1,1]) {
        box(pitch,0,-.045,end*(depth/2-.022),len+.047,.098,.063,trim);
        box(pitch,0,.047,end*(depth/2-.011),len+.082,.082,.057,cd(paint,1.222));
      }
      const n=Math.ceil(depth/(ceramic?.313:.507));
      for(let j=0;j<=n;j++) {
        const z=-depth/2+.022+j*(depth-.044)/n;
        if(ceramic && detail) tube(pitch,[-len/2-.043,.109,z],[len/2+.043,.109,z],.041,cd(paint,1.19),6);
        else box(pitch,0,.125,z,len+.092,.045,.029,cd(paint,1.234));
      }
      if(ceramic) for(let j=1;j<len/.327;j++) box(pitch,s*(len/2-j*.327),.108,0,.034,.018,depth,cd(paint,.682));
      box(o,s*(b+.014),ey-.081,0,.112,.14,depth+.013,cd(paint,.789));
      box(o,s*(b+.021),ey-.029,0,.141,.047,depth+.033,cd(paint,1.38));
    }
    tube(o,[0,top+.149,-depth/2-.08],[0,top+.149,depth/2+.08],.113,paint,8);
    if(detail) antenna(o,0,top+.236,-d*.227);
  }
  // [distance to front, frontage, depth of lot, eave, paint, roof, type, offset from street]
  const plots=[
    [[15.8,6.9,5.63,5.15,0xeee9d6,0x5b687a,'solar',2.65],
     [23.54,5.91,6.09,5.83,0xc9d3ca,0x46586c,'seam',2.96],
     [30.31,6.08,5.33,4.32,0xcaa78c,0x755c52,'tile',2.73],
     [37.47,5.82,6.55,5.88,0xe5d9c3,0x727883,'flat',3.28],
     [44.25,5.31,5.77,4.96,0xc5c9c2,0x505b64,'seam',2.69]],
    [[15.8,6.9,5.79,5.52,0xe1decd,0x465966,'seam',2.65],
     [23.46,5.81,4.84,4.72,0xe4c3a0,0x856051,'tile',2.76],
     [30.31,6.4,5.97,5.8,0xe5e2d9,0x737881,'flat',2.91],
     [37.66,5.63,5.56,5.15,0xcd9e7a,0x5a5961,'seam',2.67],
     [44.18,5.77,4.36,4.69,0xd5c8ac,0x655659,'tile',3.01]]
  ];
  for(let side of [-1,1]) plots[side>0?1:0].forEach(([start,span,w,h,c,roof,style,setback],j)=>{
    const id=j+(side>0?5:0), near=j<2, detailed=j<3;
    const o=group(g,'Residence '+id,side*(setback+w/2),0,-start-span/2,0);
    const street=group(o,'Lane frontage',-side*w/2,0,0,-side*PI/2);
    const end=group(o,'Cross wall',0,0,span/2,0);
    const rail=[0x6d6a66,0x454650,0x615850,0x665c56,0x73787c,0x60767b][id%6];
    const frame=id%3===1?0x73645b:id%3===2?0xd9d6cc:0xb5b4ab;
    const belt=h*.51;
    box(o,0,h*.5,0,w,h,span,c);
    box(o,0,.172,0,w+.076,.344,span+.071,0x949393);
    box(o,0,.372,0,w+.093,.066,span+.091,cd(c,.82));
    box(o,0,h-.092,0,w+.074,.172,span+.082,cd(c,.69));
    box(o,0,belt,0,w+.071,.138,span+.063,cd(c,.8));
    box(o,0,belt+.077,0,w+.086,.025,span+.092,trim);
    if(id===1 || id===5 || id===6) {
      for(let y=.511;y<h-.136;y+=.238) {
        box(street,0,y,.007,span,.013,.017,cd(c,.83));
        if(j===0) box(end,0,y,.007,w,.013,.017,cd(c,.83));
      }
    }
    if(j===0) {
      const u=side>0;
      pane(end,side*(u?-1.166:-1.079),h*.745,u?1.797:1.36,u?1.342:.611,frame,u?4:1,true);
      if(u) {
        balcony(end,-1.166,h*.745-.789,2.127,trim,rail,false,false);
        pane(end,1.295,h*.751,1.63,1.112,frame,1,true);
        pane(end,-.882,1.62,1.894,.91,frame,2,true);
        vent(end,1.121,2.02,0);
        ac(end,1.38,.738);
      } else {
        vent(end,-1.526,h*.674,0);
        pane(end,-1.41,1.68,1.211,.808,frame,3,true);
        box(end,-1.417,2.241,.191,1.491,.067,.489,steel).rotation.x=.174;
      }
      drain(end,-side*(w*.5-.206),h,.19,rail);
    } else if(detailed) {
      pane(end,-side*w*.229,h*.744,1.548,.976,frame,id,near);
      if (id%2) vent(end,side*w*.226,h*.765,0);
    } else box(end,-side*w*.22,h*.74,.055,1.37,1.123,.109,0x526071);
    const sign=id%2===0?1:-1;
    const center=sign*span*.179, rest=-sign*span*.281;
    const ph=Math.min(1.823, h*.332);
    pane(street,center,belt+.157+ph*.5,span*.403,ph,frame,id%4,near);
    pane(street,rest,belt+.991,span*.244,1.061,frame,(id+2)%5,near);
    balcony(street,center,belt+.05,span*.49,c,rail,id%3===1,j!==0||side>0);
    if(near) {
      box(street,center,belt+ph+.341,.194,span*.49,.08,.44,roof).rotation.x=.172;
      box(street,rest,belt+1.641,.109,span*.28,.099,.271,trim);
    }
    frontDoor(street,rest,id%2===1?0x875f4a:0x655852,id);
    pane(street,center,1.617,span*.383,1.109,frame,id%5,near);
    box(street,center,2.298,.218,span*.434,.088,.53,roof).rotation.x=.171;
    if(detailed) {
      ac(street,center+sign*.625,.466);
      vent(street,-sign*span*.047,1.911,0,.384,.314);
      drain(street,side*(span*.5-.212),h,style==='flat'||style==='solar'?.089:.308,rail);
      drain(street,-side*(span*.5-.166),h,.316,frame);
      if(near) {
        box(street,-sign*.234,.821,.081,.368,.441,.205,steel);
        box(street,-sign*.234,.842,.193,.292,.158,.045,0x9eaeb1);
        tube(street,[-sign*.234,1.016,.095],[-sign*.234,1.683,.095],.025,silver,6);
      }
    }
    rooftop(o,w,span,h,c,roof,style,near);
  });
}

function addLanterns(g){
  const root=group(g,'奉納提灯',0,0,0);
  let seed=72341;
  const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const dedications=[
    '須賀町会','若葉青果店','朝凪商店','桜屋菓子舗','和菓子松乃堂','小春茶房',
    '吉岡通り歯科','四谷法輪','高杉不動産株式会社','青葉不動産','京染つばき','三葉工務店',
    '七福屋酒店','夕凪通り商店会','藤の家','秋月庵','洋食ひなた','祥平館',
    '常磐園茶舗','千代屋呉服店','花庄','東町会','神楽坂青空堂','大廣鮨'
  ];
  // One half-circumference per cell, repeated on the reverse of each lantern.
  const tw=336,th=512,cols=6,rows=4;
  const paper=canvasTex(tw*cols,th*rows,(c)=>{
    const base=document.createElement('canvas');base.width=tw;base.height=th;
    const b=base.getContext('2d'),noise=b.createImageData(tw,th);
    for(let j=0;j<noise.data.length;j+=4){
      let r=(random()+random()-1)*18;
      noise.data[j]=244+r;noise.data[j+1]=241+r;noise.data[j+2]=231+r;noise.data[j+3]=255;
    }
    b.putImageData(noise,0,0);
    for(let k=0;k<460;k++){
      const x=random()*tw,y=random()*th;
      b.strokeStyle=random()<.5?'#c9b89c43':'#fff9e555';b.lineWidth=.64;
      b.beginPath();b.moveTo(x,y);b.lineTo(x+random()*7-3.5,y+random()*10);b.stroke();
    }
    function brush(s,x,y,w,h,color,weight){
      c.save();c.translate(x,y);c.transform(1,random()*.032-.016,random()*.038-.019,1,0,0);
      c.scale(w/100,h/100);c.textAlign='center';c.textBaseline='middle';
      c.font='900 100px "Yu Mincho","Hiragino Mincho ProN","Noto Serif CJK JP","MS Mincho","KaiTi",serif';
      c.strokeStyle=color;c.fillStyle=color;c.lineJoin='round';c.lineWidth=weight;
      c.strokeText(s,0,3);c.fillText(s,0,3);c.restore();
    }
    dedications.forEach((s,id)=>{
      c.save();c.translate(id%cols*tw,Math.floor(id/cols)*th);
      c.beginPath();c.rect(0,0,tw,th);c.clip();c.drawImage(base,0,0);
      const shadow=c.createLinearGradient(0,0,0,th);
      [[0,.36],[.085,.08],[.22,.01],[.74,.01],[.93,.13],[1,.42]]
        .forEach(([p,a])=>shadow.addColorStop(p,'rgba(64,52,42,'+a+')'));
      c.fillStyle=shadow;c.fillRect(0,0,tw,th);
      const title=[...s], pitch=Math.min(128,382/title.length);
      const dark=id%3?'#151a25':'#241e1d',shift=id%5===0?14:0;
      title.forEach((ch,k)=>{
        brush(ch,tw/2+shift+random()*4-2,th/2+(k-(title.length-1)/2)*pitch,
          Math.min(pitch*1.32,114),pitch*.98,dark,id%3?3.5:2.7);
      });
      if(shift){
        [...'奉納'].forEach((ch,k)=>brush(ch,97,106+k*37,31,35,dark,1.4));
      }
      if(id%3!==2){
        c.save();c.translate(94,405);c.rotate(-.06);c.lineWidth=3.3;c.strokeStyle='#a23221';
        c.strokeRect(-18,-25,36,50);
        brush('奉',0,-11,23,22,'#a23221',2.8);brush('納',0,10,23,22,'#a23221',2.8);c.restore();
      }
      // Shallow folded paper over bamboo hoops. The print follows the same folds.
      const n=44+(id%3),spacing=th/n;
      for(let k=0;k<n;k++){
        const y=spacing*k,fold=c.createLinearGradient(0,y,0,y+spacing);
        fold.addColorStop(0,'rgba(37,38,48,.26)');
        fold.addColorStop(.14,'rgba(81,72,74,.16)');
        fold.addColorStop(.26,'rgba(255,254,244,.22)');
        fold.addColorStop(.49,'rgba(255,255,242,.04)');
        fold.addColorStop(.88,'rgba(42,32,25,.04)');
        fold.addColorStop(1,'rgba(39,30,28,.2)');
        c.fillStyle=fold;c.fillRect(0,y,tw,spacing+.65);
      }
      c.fillStyle='rgba(100,88,73,.15)';c.fillRect(12,0,1.5,th);
      c.restore();
    });
  });
  const washi=new T.MeshLambertMaterial({map:paper,color:0xfffefa,emissiveMap:paper,emissive:0x131617});washi.userData.washi=true;
  const iron=0x373839,edge=0x575852,rust=0x56473f,black=0x242428,
    cord=0x474549,brass=0x857153,bolt=0x90908a;
  const path=[
    [.041,-.292],[.073,-.283],[.106,-.264],[.123,-.241],
    [.132,-.207],[.136,-.148],[.138,0],[.136,.148],[.132,.207],
    [.123,.241],[.106,.264],[.073,.283],[.041,.292]
  ].map(([x,y])=>new T.Vector2(x,y));
  const arc=[0],segments=12;
  for(let k=1;k<path.length;k++)arc.push(arc[k-1]+path[k].distanceTo(path[k-1]));
  const lobes=dedications.map((name,id)=>{
    const h=new T.LatheGeometry(path,segments,-PI*.5,PI),uv=h.attributes.uv;
    for(let k=0;k<uv.count;k++){
      const u=uv.getX(k),v=arc[k%path.length]/arc[arc.length-1];
      uv.setXY(k,(id%cols+.014+.972*u)/cols,1-(Math.floor(id/cols)+.012+.976*(1-v))/rows);
    }
    return h;
  });
  const cap=new T.CylinderGeometry(.045,.045,.032,12),
        lip=new T.CylinderGeometry(.049,.049,.008,12);
  function shade(parent,x,y,above,below,id,angle){
    const shell=group(parent,'提灯 · '+dedications[id],x,y+.025*(random()-.5),0,
        angle+(random()-.5)*.47);
    const scale=.965+random()*.079;
    shell.scale.set(.965+random()*.06,scale,.99);
    geo(shell,lobes[id],0,0,0,washi);
    geo(shell,lobes[id],0,0,0,washi).rotation.y=PI;
    for(const d of [-1,1]){
      geo(shell,cap,0,d*.304,0,black);
      geo(shell,lip,0,d*.293,0,id%4?iron:brass);
    }
    const hanger=above-shell.position.y,tail=below-shell.position.y;
    for(const s of [-1,1]){
      tube(shell,[s*.037,.308,0],[s*.015,.366,0],.0032,cord,4);
    }
    box(shell,0,.366,0,.035,.006,.006,cord);
    tube(shell,[0,.366,0],[0,hanger/scale,0],.0037,black,4);
    tube(shell,[0,-.317,0],[0,tail/scale,0],.0019,cord,4);
    box(parent,x,above-.03,0,.028,.027,.037,black);
  }
  const gate=group(root,'参道',0,0,.78);
  for(let d of [-1,1]){
    let x=d*2.05;
    box(gate,x,10.255,0,.123,5.21,.115,iron);
    box(gate,x,7.744,0,.154,.188,.152,black);
    box(gate,x,7.669,0,.206,.036,.212,rust);
    box(gate,x,12.861,0,.134,.025,.13,edge);
    for(let v of [-1,1]){
      box(gate,x+.08*v,7.694,0,.022,.02,.024,bolt);
      box(gate,x-.06*d,10.355,.051*v,.009,5,.009,edge);
    }
  }
  const rails=[9.90,10.865,11.74,12.63];
  for(const y of rails){
    box(gate,0,y,0,4.02,.089,.063,iron);
    box(gate,0,y+.043,0,4.025,.009,.069,edge);
    for(const d of [-1,1]){
      box(gate,d*1.951,y,0,.081,.099,.081,rust);
      tube(gate,[d*1.94,y,-.047],[d*1.94,y,.047],.014,bolt,6);
    }
  }
  let ctr=0;
  const id=()=>((ctr++)*7+3)%dedications.length;
  for(let k=0;k<2;k++){
    for(let j=0;j<12;j++){
      if(j===3+k*4||(!k&&j===11)) continue;
      shade(gate,(j-5.5)*.321,k?11.29:10.42,rails[k+1],rails[k],id(),0);
    }
  }
  // The upper rail carries a spare string of lamp holders over an empty bay.
  const wirePoint=t=>[t*3.94-1.97,12.573-.232*t*(1-t),-.011];
  for(let j=0;j<16;j++){
    const a=wirePoint(j/16),b=wirePoint((j+1)/16);
    tube(gate,a,b,.0043,black,4);
    if(j>1&&j<15){
      const y=a[1]-.044-random()*.047;
      box(gate,a[0],(y+a[1])/2,a[2],.005,a[1]-y,.005,cord);
      tube(gate,[a[0],y-.022,a[2]],[a[0],y,a[2]],.013,black,6);
    }
  }
  // Local horizontal axis follows the left wall towards the foot of the stairs.
  const bank=group(root,'石垣の奉納提灯',-2.23,0,.78,PI/2);
  const span=6.98/4;
  for(let j=0;j<=4;j++){
    const x=span*j;
    box(bank,x,8.982,0,.055,2.405,.052,iron);
    box(bank,x,7.82,0,.115,.08,.094,edge);
    box(bank,x,10.191,0,.062,.016,.065,edge);
    for(const y of [8.004,8.985,9.236,10.136]){
      box(bank,x,y,.009,.073,.069,.067,iron);
      tube(bank,[x,y,.042],[x,y,.049],.012,bolt,6);
    }
  }
  for(const y of [8.004,8.985,9.236,10.136]){
    box(bank,3.49,y,0,6.98,.051,.043,iron);
    box(bank,3.49,y+.024,.012,6.98,.006,.027,edge);
  }
  for(let k=0;k<2;k++){
    const y=k?9.68:8.52,above=k?10.136:8.985,below=k?9.236:8.004;
    for(let j=0;j<4;j++){
      for(let p=0;p<5;p++){
        const x=(j+(p+.5)/5)*span;
        if((j===1&&p===0&&!k)||(j===3&&p===4&&k)||(j===0&&!p&&k)){
          box(bank,x,above-.052,0,.015,.065,.015,cord);continue;
        }
        shade(bank,x,y,above,below,id(),-.35-random()*.35);
      }
    }
  }
  const plate=canvasTex(512,256,(c)=>{
    c.fillStyle='#363a3d';c.fillRect(0,0,512,256);
    c.lineWidth=3;c.strokeStyle='#c8c3ae';c.strokeRect(11,11,490,234);
    ink(c,'奉納提灯',256,84,76,'#f1ead4',444,700);
    ink(c,'花坂町会   祭礼委員会',256,177,34,'#d9d4c3',445,600);
  });
  box(bank,span,7.946,.049,.487,.244,.025,iron);
  plane(bank,span,7.946,.063,.472,.231,new T.MeshLambertMaterial({map:plate}));
  return root;
}

function addVending(g,withPost=true) {
  const red=0x97342a, bright=0xc3392a, burgundy=0x841522, cream=0xf3efe2;
  const black=0x19202c, dark=0x424855, silver=0xb3b6b5, white=0xe0e3db;
  const panel=(w,h,fn)=>new T.MeshLambertMaterial({map:canvasTex(w,h,fn)});
  const vm=group(g,'坂の風 · Drinks',-2.19,0,-22.07,PI/2);
  const along=(p,x,y,z,r,h,m,n=10,top=r)=>tube(p,[x,y-h*.5,z],[x,y+h*.5,z],r,m,n,top);
  const disk=(p,x,y,z,r,m,n=12)=>tube(p,[x,y,z],[x,y,z+.008],r,m,n);
  const rectText=(s,w,h,bg,fg,sz)=>panel(w,h,(c,w,h)=>{
    c.fillStyle=bg;c.fillRect(0,0,w,h);ink(c,s,w*.5,h*.527,sz,fg,w*.914,750);
  });
  function wind(c,x,y,r,color){
    c.save();c.translate(x,y);c.fillStyle=color;
    for(let j=0;j<5;j++){
      c.rotate(PI*.4);c.beginPath();c.moveTo(0,-r*.098);
      c.quadraticCurveTo(-.197*r,-r*.504,r*.206,-r);
      c.quadraticCurveTo(.758*r,-r*.415,.025*r,-r*.07);c.fill();
    }
    c.restore();
  }
  // A printed enamel side panel, visible from the stair landing.
  const art=panel(384,896,(c,w,h)=>{
    c.fillStyle='#c92027';c.fillRect(0,0,w,h);
    wind(c,192,171,111,'#fef3d7');
    [...'坂の風'].forEach((ch,j)=>ink(c,ch,192,365+135*j,143,'#fff7dc',213,900,2));
    ink(c,'SAKA NO KAZE',192,753,30,'#ffebcf',285);
    c.strokeStyle='#fff0d3';
    for(let i=0;i<3;i++){
      c.lineWidth=9-i*2;c.beginPath();c.moveTo(0,842+i*19);
      c.bezierCurveTo(159,772+i*24,188,891+i*11,384,811+i*19);c.stroke();
    }
  });
  box(vm,0,.077,0,1.13,.085,.675,dark);
  for(let x of [-.44,.44])for(let z of [-.266,.266])along(vm,x,.029,z,.052,.058,black,8);
  box(vm,0,.972,-.031,1.192,1.732,.728,red);
  box(vm,0,1.834,-.008,1.195,.024,.774,bright);
  for(let s of [-1,1]){
    plane(vm,s*.597,1.001,-.036,.681,1.592,art).rotation.y=s*PI*.5;
    box(vm,s*.594,.975,.315,.009,1.706,.014,burgundy);
    box(vm,s*.575,1.011,.357,.05,1.63,.084,red);
    along(vm,s*.55,1.395,.367,.029,.819,bright,8);
  }
  box(vm,0,1.405,.34,1.10,.815,.052,burgundy);
  box(vm,0,1.393,.364,1.084,.789,.014,white);
  box(vm,0,1.817,.372,1.15,.06,.097,red);
  box(vm,0,.54,.364,1.184,.859,.083,red);
  // An inset light box with three shelves. The product labels share one
  // texture atlas, retaining the type and colour around the curved surfaces.
  const drinks=[
    ['天然水','WATER','#8ac5dd','#115a96',true],['緑茶','GREEN TEA','#b0c553','#184426',true],
    ['白桃','PEACH','#e693ae','#fffcee',true],['みかん','ORANGE','#f18920','#fffce3',false],
    ['炭酸','SODA','#1b67b0','#fafcee',false],['珈琲','BLACK','#25222b','#f6cf7a',false],
    ['麦茶','BARLEY','#e8b450','#764027',true],['レモン','LEMON','#e9d838','#085477',false],
    ['ミルク','LATTE','#fcf2c8','#8d4337',false],['コーラ','COLA','#ad202c','#fff8d2',false],
    ['ぶどう','GRAPE','#81518d','#f5efd8',true],['炭酸水','SPARKLE','#d8e3e6','#254065',true]
  ];
  const atlas=panel(384,144*drinks.length,(c,w)=>{
    drinks.forEach(([name,latin,bg,fg],i)=>{
      c.save();c.translate(0,i*144);c.fillStyle=bg;c.fillRect(0,0,w,144);
      c.fillStyle=fg;c.fillRect(0,8,w,4);c.fillRect(0,132,w,4);
      for(let j=0;j<2;j++){
        const x=96+192*j;
        wind(c,x,32,16,fg);
        ink(c,name,x,74,38,fg,126,900,1);
        ink(c,latin,x,111,17,fg,100,900);
      }
      c.restore();
    });
  });
  const sizes=[0,1,2,3,4,5,6,7,8,9,10,11].map(id=>{
    const pet=drinks[id][4],r=pet?.0315:.0345,h=pet?.098:.117;
    const geom=new T.CylinderGeometry(r,r,h,12,1,true),uv=geom.attributes.uv;
    for(let j=0;j<uv.count;j++)uv.setY(j,(drinks.length-1-id+.03+uv.getY(j)*.94)/drinks.length);
    return geom;
  });
  const rows=[[0,0,11,11,1,1,6,6,2,10,0],[4,4,7,3,3,9,9,2,10,1,11],[5,5,8,8,5,1,6,7,9,3,4]];
  const tag=rectText('¥130',144,56,'#f6f4eb','#23354c',41);
  for(let j=0;j<3;j++){
    const y=1.571-j*.252;
    box(vm,0,y+.098,.371,1.061,.201,.009,light(0xe7eff0));
    box(vm,0,y-.019,.396,1.079,.061,.091,white);
    box(vm,0,y+.005,.442,1.079,.008,.005,dark);
    box(vm,0,y+.196,.411,1.034,.008,.031,light(0xfefff1));
    for(let k=0;k<11;k++){
      const id=rows[j][k],x=(k-5)*.095,pet=drinks[id][4],z=.413;
      const wash=pet?0xc3d3d4:silver;
      along(vm,x,y+.018,z,.032,.026,wash,10);
      geo(vm,sizes[id],x,y+(pet?.079:.089),z,atlas).rotation.y=-PI*.5;
      if(pet){
        along(vm,x,y+.14,z,.031,.03,wash,10,.015);
        along(vm,x,y+.164,z,.016,.018,id===1||id===6?0x397c40:cream,10);
      } else along(vm,x,y+.15,z,.033,.008,silver,10,.029);
      plane(vm,x,y+.014,.452,.059,.023,tag);
      box(vm,x,y-.022,.447,.072,.024,.011,black);
      box(vm,x,y-.022,.454,.061,.014,.007,light(j===2&&k<5?0xe3563d:0x298ac3));
      box(vm,x,y-.02,.459,.028,.005,.004,light(0xebfaff));
    }
  }
  for(const s of [-1,1])box(vm,s*.546,1.397,.42,.021,.782,.066,red);
  box(vm,0,.993,.415,1.115,.061,.076,bright);
  // Payment unit, return lever, status display and an advertising panel.
  box(vm,.343,.739,.419,.334,.394,.039,burgundy);
  box(vm,.343,.749,.442,.322,.369,.023,dark);
  box(vm,.335,.857,.462,.259,.086,.03,black);
  plane(vm,.334,.857,.479,.206,.059,rectText('販売中   0 円',280,80,'#182226','#8df6a1',52));
  disk(vm,.261,.744,.454,.057,silver);
  disk(vm,.261,.744,.464,.043,black);
  box(vm,.261,.745,.477,.012,.06,.013,silver);
  disk(vm,.409,.741,.455,.046,0xf1b72d);
  box(vm,.431,.731,.477,.082,.021,.022,0xe39b2a).rotation.z=-.43;
  box(vm,.342,.611,.462,.249,.059,.023,black);
  box(vm,.342,.621,.478,.207,.009,.011,silver);
  box(vm,.395,.449,.424,.176,.135,.041,burgundy);
  box(vm,.395,.442,.449,.126,.075,.017,black);
  const poster=panel(512,256,(c,w,h)=>{
    c.fillStyle='#f9ebc5';c.fillRect(0,0,w,h);
    c.fillStyle='#1d5875';c.fillRect(0,197,w,59);
    wind(c,102,98,74,'#cb332b');
    ink(c,'坂の風',334,88,92,'#b62b31',297,900,2);
    ink(c,'SAKA NO KAZE',330,160,27,'#164761',276,900);
    ink(c,'冷たい お飲みもの',256,225,32,'#fffce5',429);
  });
  box(vm,-.211,.766,.411,.629,.33,.022,burgundy);
  plane(vm,-.211,.766,.425,.608,.304,poster);
  box(vm,-.121,.358,.414,.796,.228,.023,burgundy);
  box(vm,-.121,.358,.431,.763,.204,.031,black);
  box(vm,-.121,.353,.448,.712,.147,.015,0x383d44).rotation.x=-.129;
  box(vm,-.121,.418,.462,.704,.009,.009,silver);
  plane(vm,-.121,.352,.466,.172,.042,rectText('取出口',192,48,'#383d44','#ecede1',39));
  for(let i=0;i<6;i++)box(vm,.395,.198+i*.022,.409,.262,.009,.01,burgundy);
  // Recyclables bin with two inset openings.
  const bin=group(g,'Recycle',-2.31,0,-21.138,PI/2);
  box(bin,0,.419,0,.478,.786,.454,0xd6d3c4);
  box(bin,0,.04,0,.44,.08,.403,dark);
  box(bin,0,.819,.008,.505,.085,.485,0xa5aaa0);
  box(bin,0,.831,.008,.496,.057,.488,cream);
  for(const x of [-.112,.112]){
    disk(bin,x,.67,.229,.085,silver);
    disk(bin,x,.67,.238,.066,black);
    disk(bin,x,.675,.247,.055,0x0f1420);
  }
  plane(bin,0,.486,.23,.392,.091,rectText('空き缶・ペットボトル',420,96,'#255e77','#f8f6da',44));
  plane(bin,0,.295,.23,.189,.189,rectText('♻',144,144,'#d6d3c4','#287458',110));
  if(!withPost)return;
  // Beyond the end of the retaining wall, on the level street.
  const post=group(g,'郵便 · Street postbox',-1.76,0,-17.12,0);
  box(post,0,.043,0,.381,.086,.359,0x838487);
  along(post,0,.421,0,.066,.746,0x404553,10);
  along(post,0,.131,0,.096,.11,0x515459,10);
  box(post,0,.792,0,.405,.073,.292,burgundy);
  box(post,0,1.118,0,.53,.627,.391,red);
  box(post,0,1.435,.008,.561,.052,.419,bright);
  box(post,0,1.267,.208,.442,.097,.033,burgundy);
  box(post,0,1.27,.227,.377,.058,.013,black);
  box(post,0,1.327,.247,.467,.033,.119,bright).rotation.x=.171;
  box(post,0,1.393,.199,.329,.049,.017,red);
  plane(post,0,1.393,.21,.314,.041,rectText('郵   便   POST',314,41,'#c92027','#f9f5eb',35));
  const mark=rectText('〒',184,184,'#c92027','#fff9ed',164);
  for(const s of [-1,1])plane(post,.266*s,1.171,0,.238,.238,mark).rotation.y=s*PI/2;
  plane(post,0,1.112,.198,.185,.185,mark);
  plane(post,0,.935,.2,.327,.122,panel(288,112,(c,w,h)=>{
    c.fillStyle='#eee9d7';c.fillRect(0,0,w,h);
    ink(c,'取 集 時 刻',144,19,24,'#263b4a',186);
    c.fillStyle='#52616a';c.fillRect(8,36,272,2);
    ink(c,'平日    10:30   14:20',144,59,22,'#213a51',246);
    ink(c,'休日    11:20   15:10',144,88,22,'#b93b27',246);
  }));
  for(const s of [-1,1])box(post,s*.222,1.033,.207,.018,.223,.023,burgundy);
}

const hill=group(world,'The stone staircase'),base=group(world,'Hillside'),lane=group(world,'Alley at the foot'),greens=group(world,'Gardens'),lanterns=group(world,'Dedication lanterns'),poles=group(world,'Utility poles'),horizon=group(world,'Distant town');
const topY=7.65,stepH=.17,stepD=.32;
function heightOnStairs(z){
 const p=clamp(-z,0,16.8),f=Math.min(2,Math.floor(p/6));return topY-2.55*f-Math.min(4.8,p-6*f)*.53125
}
function slabMaterial(type,tint,repeatU=1,repeatV=1){
 const wall=type==='wall',rock=type==='rock',street=type==='street',w=wall||street?1024:512,h=wall||rock||street?w:256;
 let m=canvasTex(w,h,(c,w,h)=>{
  c.fillStyle=tint;c.fillRect(0,0,w,h);
  for(let scale=0;scale<7;scale++){
   let s=4*Math.pow(2,scale),cv=document.createElement('canvas');cv.width=s;cv.height=wall?Math.ceil(s/3):s;
   let dc=cv.getContext('2d'),b=dc.createImageData(s,cv.height);
   for(let i=0;i<b.data.length;i+=4){
    let k=rnd()<.5?20:250;b.data[i]=k;b.data[i+1]=k+4;b.data[i+2]=k+2;b.data[i+3]=rnd()*(rock?63:wall?29:22)
   }
   dc.putImageData(b,0,0);c.drawImage(cv,0,0,w,h)
  }
  let data=c.getImageData(0,0,w,h);
  for(let i=0;i<data.data.length;i+=4){let k=(rnd()-.5)*(street?32:rock?53:wall?20:36);for(let j=0;j<3;j++)data.data[i+j]+=k}
  c.putImageData(data,0,0);
  if(wall){
   for(let x=0;x<8;x++)for(let y=0;y<8;y++){
    let a=128*x+64,b=128*y+64;c.fillStyle='#38354269';c.beginPath();c.arc(a,b,5.2,0,2*PI);c.fill();
    c.fillStyle='#fff8ed5c';c.beginPath();c.arc(a,b+2.1,4.2,0,2*PI);c.fill()
   }
   for(let i=0;i<4;i++){
    for(let d=0;d<2;d++){c.fillStyle=d===0?'#504b505d':'#fffff653';c.fillRect(0,i*256+d*2,w,2);c.fillRect(i*256+d*2,0,2,h)}
   }
   for(let j=0;j<450;j++){
    let y=Math.floor(4*rnd())*256,gr=c.createLinearGradient(0,y,0,y+240);gr.addColorStop(0,'#31373d13');gr.addColorStop(1,'#cec5ae00');c.fillStyle=gr;c.fillRect(rnd()*w,y,rnd()*26,235)
   }
  }
  if(rock){
   for(let i=0;i<4;i++)for(let j=-1;j<3;j++){
    let x=248*j+(i%2)*126+rnd()*12,y=i*128;
    c.beginPath();c.roundRect(x+1,y+1,245,125,7+rnd()*8);c.fillStyle=choose(['#00080e29','#e7ecfb23','#74889918','#6578652c']);c.fill();
    c.strokeStyle='#101d2597';c.lineWidth=5;c.stroke();
    c.fillStyle='#ffffff33';c.fillRect(x+12,y+4,218,5)
   }
  }
  if(type==='tile'||type==='riser'){
   let gr=c.createLinearGradient(0,0,0,h);gr.addColorStop(0,type==='tile'?'#ffedbb1a':'#311e2948');gr.addColorStop(.23,'#ffffff00');gr.addColorStop(.79,'#25303a00');gr.addColorStop(1,'#1e2b3b3d');c.fillStyle=gr;c.fillRect(0,0,w,h);
   c.lineWidth=4;c.strokeStyle='#29303955';c.strokeRect(0,0,w,h)
  }
 });
 m.wrapS=m.wrapT=T.RepeatWrapping;m.repeat.set(repeatU,repeatV);
 return new T.MeshLambertMaterial({map:m})
}
const greyTiles=['#bbb6ac','#b5b5b3','#bcb7b3','#b3b3ae'].map(k=>slabMaterial('tile',k));
const roughSlate=slabMaterial('rock','#787967'),shuttered=slabMaterial('wall','#b2aba0'),granite=slabMaterial('riser','#757775'),blacktop=slabMaterial('street','#655f61',1,6);
const rail=new T.MeshStandardMaterial({color:0xd23120,metalness:.16,roughness:.23});
function stairRun(){
 const g=hill;
 const darkStone=0x545965;
 for(let f=0;f<3;f++){
  let by=topY-2.55*f,bz=-f*6;
  for(let i=0;i<15;i++){
   let y=by-.17*(i+1),z=bz-(i+.5)*.32;
   box(g,0,y-.501,z,3.96,.94,.32,0x69696b);
   for(let j=0;j<5;j++){
    let w=.792,x=(j-2)*w;
    box(g,x,y-.021,z+.001,w-.002,.042,.33,choose(greyTiles));
    // Riser faces down the slope, the lip picks up sunlight.
    box(g,x,y-.107,z-.161,w-.004,.13,.005,granite);
    box(g,x,y-.016,z-.164,w-.002,.028,.015,0xafa188);
    box(g,x,y-.044,z-.166,w-.002,.009,.009,darkStone);
    box(g,x,y+.001,z-.12,w-.004,.003,.013,0x958e83)
   }
  }
  if(f<2){
    box(g,0,by-2.835,bz-5.4,3.96,.521,1.21,darkStone);
    for(let i=0;i<3;i++)for(let j=0;j<5;j++)box(g,(j-2)*.792,by-2.563,bz-5-i*.4,.79,.026,.398,choose(greyTiles))
  }
 }
 for(let i=0;i<3;i++)for(let j=0;j<5;j++)box(g,(j-2)*.792,7.635,.2+i*.4,.789,.03,.397,choose(greyTiles));
 box(g,0,7.02,4.94,5.39,1.204,10.02,0x99999e);
 ground(g,0,7.627,5.51,5.52,8.66,slabMaterial('street','#a09a95',2,3));
 for(let s of [-1,1]){
  let x=s*2.019;
  for(let f=0;f<3;f++){
   let by=topY-2.55*f,bz=-6*f;
   const beam=box(g,x,by-1.396,bz-2.4,.185,.352,5.455,0x787c79);beam.rotation.x=-Math.atan(.53125);
   if(f<2)box(g,x,by-2.612,bz-5.4,.139,.21,1.236,0x898984);
   for(let i=0;i<15;i++)box(g,x,by-.433-i*.17,bz-.16-i*.32,.128,.53,.323,0x525057);
  }
 }
 for(let x of [-1.886,0,1.886]){
  let post=(y,z)=>{
   tube(g,[x,y-.092,z],[x,y+.957,z],.032,rail,12);
   tube(g,[x,y-.042,z],[x,y+.003,z],.057,0x5d504a,12);
   tube(g,[x,y+.004,z],[x,y+.068,z],.035,0x84342e,10)
  };
  for(let f=0;f<3;f++){
   let by=topY-2.55*f,bz=-6*f;
   for(let j=0;j<=4;j++)post(by-j*.6375,bz-1.2*j);
   for(let y of [.491,.949]){
    let radius=y<.6?.023:.036;
    let p=[x,by+y,bz],q=[x,by+y-2.55,bz-4.8];
    tube(g,p,q,radius,rail,14);
    for(let pt of [p,q])ball(g,...pt,radius*1.015,radius*1.015,radius*1.015,rail,12);
    if(f<2&&x!==0)tube(g,q,[x,by+y-2.55,bz-6],radius,rail,12);
   }
  }
 }
 // Drain slots and studs on the top landing.
 for(let side of [-1,1]){
  box(g,side*1.776,7.653,.912,.274,.012,.442,0x393a3b);
  for(let i=0;i<10;i++)box(g,side*1.776,7.664,.714+.044*i,.258,.009,.015,0x7c7c72)
 }
 for(let z of [-11.721,-5.721,.411])for(let j=0;j<28;j++)tube(g,[-1.735+j*.128,heightOnStairs(z)+.001,z],[-1.735+j*.128,heightOnStairs(z)+.007,z],.014,0xaf9168,7);
}
function gardenWalls(){
 const g=base;
 // stepped stone hillside supporting the shrine and the upper landing
 for(let [end,start,h] of [[-6.35,7.6,7.78],[-8.83,-6.35,6.78],[-11.57,-8.83,5.49],[-14,-11.57,4.1],[-16.41,-14,2.74]]){
   const len=start-end,mid=(end+start)*.5;
   box(g,-5.425,h/2-.41,mid,6.65,h+.82,len,0x677268);
   let n=Math.ceil(len/2.9),d=len/n;
   for(let a=0;a<n;a++)for(let j=0;j<Math.ceil(h/2.13);j++){
    let o=plane(g,-2.094,h-1.065-j*2.13,end+(a+.5)*d,d+.004,2.134,roughSlate);o.rotation.y=PI/2
   }
   box(g,-2.35,h+.033,mid,.538,.087,len,0xa0a08c);
   box(g,-2.425,h+.106,mid,.215,.082,len,0x858477);
   for(let y of [.35,.72,1.15])box(g,-2.25,h+y,mid,.042,.041,len,0x3b4142);
   for(let j=0;j<Math.ceil(len/1.34);j++)box(g,-2.25,h+.579,end+j*1.34,.051,1.161,.051,0x333a41)
 }
 for(let [z0,z1,h] of [[1.47,8.7,7.66],[-9.21,-8.36,4.44],[-12.4,-9.21,3.71],[-14.2,-12.4,2.91],[-16.58,-14.2,1.45]]){
  let w=z1-z0,z=(z0+z1)/2;
  box(g,5.285,h/2-.38,z,6.35,h+.76,w,0xa8a196);
  let n=Math.ceil(w/4.38);
  for(let i=0;i<n;i++)for(let j=0;j<Math.ceil(h/4.25);j++){
   plane(g,2.103,h-2.125-j*4.25,z0+(i+.5)*w/n,w/n+.003,4.252,shuttered).rotation.y=-PI/2
  }
  box(g,2.147,h+.029,z,.202,.082,w,0xb9b4a9)
 }
 buildTerrace(g);
 // Slim residential street light at the edge of the long stair
 let lamp=group(g,'Slope lantern',-1.757,2.565,-10.59),metal=0x737880;
 tube(lamp,[0,-.034,0],[0,6.78,0],.077,metal,14,.051);
 for(let y of [.54,2.31,6.41,6.555])tube(lamp,[0,y,0],[0,y+.069,0],.083,0x383e4b);
 const arm=box(lamp,.441,6.695,0,1.053,.109,.209,0x535968);arm.rotation.z=.241;
 box(lamp,.481,6.653,0,.833,.071,.193,0xd6d8d4).rotation.z=.241
}


const glassPanes=new T.MeshStandardMaterial({color:0x5e8c91,metalness:.28,roughness:.12,emissive:0x0e242b,envMapIntensity:1.38});
const brass=new T.MeshStandardMaterial({color:0x54676a,roughness:.34,metalness:.35});
function buildTerrace(g){
 const saved=seed;seed=9237;
 
 box(g,5.848,6.13,1.388,5.278,.597,.292,0x756857);
 box(g,5.781,7.678,1.624,5.257,.099,.294,0x9b9a85);
 const house=group(g,'Garden house · 四谷',0,0,0);
 const cream=0xebdfc8,linen=0xf1e9dc,cap=0x6a7976,blue=0x547982,iron=0x414a50,oak=0x885c3c;
 const render=slabMaterial('tile','#e6d9c0',1,1);
 const x0=3.264,x1=8.52,z0=-8.317,z1=1.252,mid=(z0+z1)/2,full=z1-z0;
 const eave=5.417,rise=1.006,run=.868,deck=eave+rise,angle=Math.atan2(rise,run),len=Math.hypot(rise,run);
 // The cut follows the landings instead of carrying a parapet at a fixed elevation.
 for(const [za,zb] of [[-8.4,-6],[-6,-4.8],[-4.8,0],[0,1.5]]){
  const a=heightOnStairs(za),b=heightOnStairs(zb),z=(za+zb)*.5,y=(a+b)*.5;
  const slope=-Math.atan2(b-a,zb-za),length=Math.hypot(zb-za,b-a);
  const bed=box(house,2.737,y-.191,z,1.271,.251,length+.15,0x534836);bed.rotation.x=slope;
  const cur=box(house,2.18,y-.061,z,.246,.244,length+.092,0x807f73);cur.rotation.x=slope;
  box(house,2.176,y+.076,z,.239,.042,length+.027,0xa4a398).rotation.x=slope;
  for(let i=0;i<Math.round(length);i++){
    const f=(i+.5)/Math.round(length);
    box(house,2.176,a+(b-a)*f+.077,za+(zb-za)*f,.241,.045,.009,0x5a574f).rotation.x=slope
  }
  for(let j=0,n=Math.ceil(length/.175);j<n;j++){
   const t=(j+.5)/n,h=a+t*(b-a);
   box(house,2.745,(h-.6)/2,za+(zb-za)*t,1.218,h+.196,(zb-za)/n+.0003,0x616352)
  }
 }
 // Plaster façade with a chamfered run of skylights facing the hillside.
 box(house,(x1+x0)/2,eave*.5,mid,x1-x0,eave,full,render);
 box(house,(x1+x0+run)*.5,eave+rise/2,mid,x1-x0-run,rise,full,cream);
 let shape=new T.Shape();shape.moveTo(x0,eave);shape.lineTo(x0+run+.01,eave);shape.lineTo(x0+run+.01,deck);shape.closePath();
 geo(house,new T.ExtrudeGeometry(shape,{depth:full,steps:1,bevelEnabled:false}),0,0,z0,cream);
 box(house,x0+.446,eave+rise/2-.005,mid,len,.105,full+.07,linen).rotation.z=angle;
 box(house,x0-.042,eave-.022,mid,.163,.116,full+.129,cream);
 box(house,x0-.121,eave-.081,mid,.023,.044,full+.079,iron);
 const skylight=group(house,'Sloped glass',x0+run*.5,eave+rise*.5,mid);
 skylight.rotation.z=angle;
 for(let panel=0;panel<3;panel++){
   const span=2.773,z=(panel-1)*3.032;
   box(skylight,0,.064,z,len*.864,.041,span+.102,iron);
   for(let j=0;j<4;j++){
    let zz=z+(j-1.5)*span/4;
    box(skylight,0,.088,zz,len*.794,.021,span/4-.032,glassPanes);
    box(skylight,0,.109,zz-span/8,len*.865,.038,.036,brass);
    box(skylight,-len*.28,.123,zz-span/8,.081,.018,.055,0xb1bdb6);
    box(skylight,.131,.102,zz,.022,.009,span/4,0x516d74);
   }
   for(let s of [-1,1]){
    box(skylight,s*len*.414,.109,z,.055,.051,span+.102,brass);
    box(skylight,s*len*.42,.139,z,.013,.008,span+.118,0x99a7a6);
    box(skylight,0,.107,z+s*span*.51,len*.863,.061,.052,cap)
   }
 }
 // Windows and services show on the uphill approach.
 for(let zz of [-6.62,-2.78,.12]){
  const o=group(house,'Recessed timber sash',x0-.003,4.338,zz,-PI/2);
  box(o,0,0,0,1.775,1.025,.085,0x51423a);
  for(let side of [-1,1])box(o,.417*side,.002,.038,.795,.896,.03,glassPanes);
  for(let x of [-.83,-.018,.83])box(o,x,0,.069,.049,.95,.055,oak);
  for(let k=0;k<8;k++)box(o,.09+k*.094,.01,.124,.041,.937,.069,oak);
  for(let s of [-1,1])box(o,0,.475*s,.082,1.808,.061,.186,cream)
 }
 for(let z of [z0+.31,-4.702,-1.21]){
  tube(house,[x0-.069,.308,z],[x0-.069,5.311,z],.052,0x696764,12);
  for(let y of [2.9,4.68,5.13])tube(house,[x0-.069,y,z],[x0-.069,y+.063,z],.066,0x484847,12)
 }
 for(let x of [4.668,6.031,7.431]){
   const w=group(house,'Southern windows',x,4.692,z0-.028,PI);
   box(w,0,0,0,1.107,1.626,.114,0x3c4749);
   box(w,0,0,.059,.99,1.531,.044,glassPanes);
   for(let s of [-1,0,1])box(w,s*.511,0,.092,.043,1.57,.058,0x70746d);
   for(let y of [-.785,.087,.801])box(w,0,y,.087,1.069,.039,.056,0x6b6f6b);
   box(w,0,.922,.093,1.24,.061,.315,iron)
 }
 // Roof garden, cedar boards, thin rails, coping and drainage.
 box(house,6.289,deck+.025,mid,4.464,.098,full+.12,0x646e69);
 for(let j=0;j<42;j++){
  box(house,6.351,deck+.087,z0+.114+j*.227,4.107,.041,.217,choose([0x9b7759,0xab896c,0x9b7c67,0xb38f6c,0xa98b70]))
 }
 for(let z of [z0+.058,z1-.058]){
   box(house,6.27,deck+.191,z,4.522,.326,.168,cream);box(house,6.27,deck+.372,z,4.589,.058,.213,cap)
 }
 for(let x of [4.198,8.416]){
  box(house,x,deck+.231,mid,.17,.344,full-.132,cream);
  box(house,x,deck+.416,mid,.215,.055,full-.042,0x5b6662)
 }
 for(let k=0;k<5;k++){
   let zz=z0+1.05+k*1.866;
   box(house,4.651,deck+.258,zz,.747,.354,1.777,0x717972);
   box(house,4.651,deck+.461,zz,.789,.071,1.818,0x8f9b8e);
   box(house,4.651,deck+.504,zz,.7,.022,1.729,0x524739)
 }
 for(let side of [-1,1]){
    const z=mid+side*(full*.5-.13);
    for(let i=0;i<4;i++)tube(house,[4.786+i*1.191,deck+.4,z],[4.786+i*1.191,deck+1.049,z],.019,brass,9);
    for(let h of [.612,1.044])tube(house,[4.76,deck+h,z],[8.411,deck+h,z],.019,brass,9)
 }
 for(let i=0;i<8;i++)tube(house,[8.38,deck+.4,z0+.13+i*1.33],[8.38,deck+1.046,z0+.13+i*1.33],.022,brass);
 for(let h of [.612,1.044])tube(house,[8.38,deck+h,z0+.08],[8.38,deck+h,z1-.08],.022,brass);
 for(let i=0;i<8;i++)tube(house,[5.066,deck+.132,z0+.13+i*1.33],[5.066,deck+.998,z0+.13+i*1.33],.014,brass);
 tube(house,[5.066,deck+.998,z0+.085],[5.066,deck+.998,z1-.08],.019,brass);
 let bench=group(house,'Cedar bench',6.891,deck+.116,-1.58,PI*.5);
 for(let s of [-1,1])for(let a of [-1,1])box(bench,s*.78,.209,a*.193,.051,.417,.047,iron);
 for(let i=0;i<5;i++)box(bench,0,.435,(i-2)*.105,1.941,.061,.094,0xb28155);
 for(let x of [5.81,6.312,7.914]){
  tube(house,[x,deck+.118,-7.682],[x,deck+.479,-7.682],.137,0x9d5b38,14,.221);
  tube(house,[x,deck+.442,-7.682],[x,deck+.49,-7.682],.228,0xbf7956,14)
 }
 seed=saved;
}

// Small shrine details in the reverse view. The open passage leads back to the upper lane.
function gardenEntry(){
 const old=seed;seed=31933;
 const g=group(base,'Upper lane',0,7.62,0),stone=0x999487,trim=0x4c5053;
 const lightBox=new T.MeshLambertMaterial({color:0xffefc9});lightBox.userData.washi=true;
 const graniteFace=slabMaterial('rock','#a8a69a');
 for(let x=-16.8;x<=16.8;x+=2.4){
   box(g,x,1.033,11.908,2.4,1.759,.196,0xdfd7bd);
   plane(g,x,.282,11.803,2.399,.558,graniteFace).rotation.y=PI;
   for(let y of [.527,1.813])box(g,x,y,11.782,2.41,.074,.127,0x857869);
   box(g,x+1.2,1.208,11.756,.139,1.309,.156,0x645c54);
   box(g,x,1.926,12.048,2.407,.144,.884,0x46494a).rotation.x=-.18;
   for(let n=-6;n<=6;n++){
     const a=x+n*.184;
     tube(g,[a,1.891,11.596],[a,2.051,12.5],.063,choose([0x606565,0x595f63,0x64656e]),7,.058)
   }
 }
 for(let d of [-1,1]){
   const x=d*1.838,z=5.637;
   let lamp=group(g,'Stone lantern',x,0,z);
   for(let [y,w,h]of [[.058,.609,.106],[.149,.488,.09],[.261,.408,.144],[.761,.399,.122],[.835,.564,.084],[.919,.472,.084],[1.361,.528,.076]])
     box(lamp,0,y,0,w,h,w,stone);
   tube(lamp,[0,.314,0],[0,.73,0],.189,0x837f79,8,.156);
   box(lamp,0,1.137,0,.346,.377,.346,lightBox);
   for(let i of [-1,1])for(let j of [-1,1])box(lamp,i*.186,1.136,j*.186,.065,.446,.065,stone);
   for(let i of [-1,1]){
    box(lamp,i*.189,1.134,0,.035,.411,.027,trim);
    box(lamp,0,1.134,i*.189,.026,.411,.036,trim)
   }
   tube(lamp,[0,1.377,0],[0,1.452,0],.511,0x5d6261,4,.495).rotation.y=Q;
   tube(lamp,[0,1.451,0],[0,1.651,0],.484,0x868882,4,.123).rotation.y=Q;
   ball(lamp,0,1.717,0,.088,.119,.09,0x666861,9);
   // exposed cedar rails on the back of the perimeter fence
   for(let i=0;i<6;i++){
     const p=d*(2.208+i*1.22);
     box(g,p,.676,6.112,.149,1.419,.134,0x543d33);
     box(g,p,.146,6.112,.229,.264,.22,stone)
   }
   for(let y of [.41,1.067])box(g,5.257*d,y,6.164,6.351,.106,.097,0x493a34);
   for(let i=0;i<4;i++)box(g,1.45*d,-.012,1.73+i*1.47,.196,.129,1.457,stone);
   // Tapered cobbles around the trees.
   for(let j=0;j<21;j++){
    const a=j*.3,k=.575+.038*rnd();
    box(g,(d>0?2.953:-3.584)+Math.cos(a)*k,d>0?.063:.208,(d>0?4.659:2.73)+Math.sin(a)*k,.152,.117+.032*rnd(),.17,choose([0x74726b,0x737269,0x9c917b])).rotation.y=-a
   }
 }
 const board=group(g,'Neighbourhood bulletin',1.341,0,11.35,PI);
 const boardMat=canvasTex(1024,480,(c,w,h)=>{
   c.fillStyle='#594132';c.fillRect(0,0,w,h);
   for(let i=0;i<15;i++){
     c.fillStyle=choose(['#695041','#7e5541','#795542']);c.fillRect(i*69,0,67,480);
     for(let j=0;j<28;j++){c.fillStyle='#3b231932';c.fillRect(i*69+rnd()*65,rnd()*h,2,50+rnd()*230)}
   }
   c.fillStyle='#48362c';c.fillRect(280,8,460,72);ink(c,'町 内 掲 示 板',510,49,44,'#f7e9cb',406,600);
   const notices=['夏祭り','四谷だより','回覧','子ども会','清掃の日'];
   for(let i=0;i<5;i++){
    c.save();c.translate(122+i*194,255+rnd()*42);c.rotate((rnd()-.5)*.13);
    c.fillStyle='#11101160';c.fillRect(-77,-119,165,267);
    c.fillStyle=['#ffe4cf','#eee9d6','#faefde','#97d3d6','#e7dbb5'][i];c.fillRect(-82,-129,164,267);
    let col=['#c33e24','#305684','#786253','#207086','#ad462e'][i];
    ink(c,notices[i],0,-92,33,col,147,700);
    if(i===0||i===3){
     c.fillStyle=col;c.beginPath();c.arc(0,-2,51,0,2*PI);c.fill();ink(c,i?'遊':'祭',0,0,70,'#efe8d1',76,850)
    }else for(let j=0;j<5;j++)for(let k=0;k<12;k++){
      c.fillStyle='#3733348a';c.fillRect(-66+j*28,-59+k*9,19*rnd()+7,4)
    }
    for(let j=0;j<5;j++){c.fillStyle='#3f4d5286';c.fillRect(-64,66+j*11,82+rnd()*49,5)}
    for(let x of [-71,71]){c.fillStyle='#695347';c.fillRect(x,-118,7,8)}
    c.restore()
   }
 });
 for(let x of [-1.321,1.321]){
  box(board,x,1.069,0,.158,2.121,.163,0x684333);box(board,x,.207,0,.253,.383,.241,0x77716a)
 }
 box(board,0,1.329,0,2.555,1.257,.129,0x483829);
 plane(board,0,1.332,.069,2.438,1.146,new T.MeshLambertMaterial({map:boardMat}));
 box(board,0,1.989,0,3.085,.141,.486,0x5e382b);
 box(board,0,2.09,0,3.124,.09,.692,0x425958).rotation.x=.212;
 box(board,0,2.064,.341,3.156,.114,.049,0x49746d);
 seed=old
}

function neighborhood(){
 const g=lane;
 ground(g,0,-.004,-35.47,16.74,41.46,blacktop);
 for(let s of [-1,1]){
  for(let i=0;i<33;i++){
    let z=-16.164-i*1.03;
    box(g,s*2.535,.001,z,1.39,.03,1.025,0xa5a294);
    box(g,s*1.91,.014,z,.145,.012,1.022,0x8f8a80);
    if(i%4===1)for(let j=-3;j<4;j++)box(g,s*1.91,.019,z+.041*j,.113,.012,.022,0x494d54)
  }
  box(g,5.09*s,-.25,-28.055,5.92,.49,41.4,0x959289)
 }
 for(let z of [-19.39,-28.57,-41.372]){
  let p=group(g,'Manhole',.36,.002,z);
  tube(p,[0,0,0],[0,.005,0],.34,0x252f39,32);
  tube(p,[0,.005,0],[0,.008,0],.313,0x505657,32);
  for(let n=0;n<22;n++){let a=PI*n/11;
   for(let r of [.146,.212,.277])box(p,r*Math.sin(a),.012,r*Math.cos(a),r*.181,.007,.031,0x323237).rotation.y=a}
  tube(p,[0,.007,0],[0,.017,0],.101,0x303139,14)
 }
 let m=label(272,1024,(c,w,h)=>{c.fillStyle='#615f61';c.fillRect(0,0,w,h);[...'止まれ'].reverse().forEach((ch,i)=>ink(c,ch,w*.5,i*320+179,271,'#e8e2ce',219,800))},.734);
 ground(g,.062,.006,-44,1.21,4.71,m);box(g,0,.006,-47.1,3.6,.01,.2,0xe2ddd2);
 addLaneHouses(g);addPoles(poles);addLanterns(lanterns);
 if(typeof addVending==='function')addVending(g,false);
 for(let [x,z,r] of [[-2.29,-25.21,.28],[2.07,-26.48,-.28],[2.121,-33.65,-.19]]){
   const bike=makeBike(Math.floor(rnd()*5));add(g,bike,x,.023,z,PI/2+r);shade(g,x,z,1.2,3.25,.035)
 }
 // Cream horizontal boarding, shutters and tiled roof adjacent to stair path.
 const home=group(base,'House with balcony',3.59,0,-12.03,-PI/2);
 home.scale.y=.90;
 const oldSeed=seed;
 const kawara=canvasTex(1024,1024,(c,w,h)=>{
   c.fillStyle='#3e596e';c.fillRect(0,0,w,h);
   for(let j=0;j<14;j++)for(let i=0;i<29;i++){
    let x=j*w/14,y=i*h/29;
    c.fillStyle=choose(['#476577','#456277','#4c677e','#46647a','#45617b']);
    c.fillRect(x,y,w/14,h/29);
    let gr=c.createLinearGradient(x,y,x+w/14,y);
    for(let [k,col] of [[0,'#172541c0'],[.07,'#2131424b'],[.33,'#58738a20'],[.87,'#7898a13a'],[.95,'#c9eaee59'],[1,'#1717378a']])gr.addColorStop(k,col);
    c.fillStyle=gr;c.fillRect(x,y,w/14,h/29);
    c.fillStyle='#dae1dc38';c.fillRect(x,y+1,w/14,2)
   }
 });
 seed=oldSeed;
 let tileMat=new T.MeshLambertMaterial({map:kawara});
 box(home,0,3.66,-2.49,6.17,7.32,4.98,0xf1e5ca);
 for(let s of [-1,1]){
   let angle=s*.363;
   const roof=box(home,s*1.68,7.84,-2.52,3.68,.146,5.91,tileMat);roof.rotation.z=-angle;
   for(let j=0;j<29;j++)box(home,s*1.68,7.925,.34-j*.205,3.657,.026,.023,0x678392).rotation.z=-angle;
   box(home,s*3.37,7.18,-2.529,.143,.222,5.94,0x32475b);
   box(home,s*1.68,7.72,-2.52,3.68,.128,5.78,0xc5b9a0).rotation.z=-angle;
   tube(home,[s*2.934,.063,.143],[s*2.934,7.27,.143],.064,0x96897d);
   const e=group(home,'Gable',0,0,s>0?.014:-5,s>0?0:PI);
   for(let j=0;j<17;j++)box(e,0,7.34+j*.064,.016,5.79-j*.338,.067,.062,0xe6ddcf)
 }
 box(home,0,8.492,-2.52,.129,.149,5.951,0x577087);
 for(let j=0;j<18;j++){
   let z=.44-j*.33;tube(home,[0,8.554,z],[0,8.554,z-.324],.093,0x537684,9,.106)
 }
 for(let s of [-1,1]){
   tube(home,[3.37*s,7.179,.454],[3.37*s,7.179,-5.482],.099,0x48565c,10);
   for(let i=0;i<9;i++)box(home,3.371*s,7.139,.31-i*.703,.258,.114,.048,0x38495a)
 }
 for(let i=0;i<41;i++)box(home,0,i*.17+.25,.008,6.144,.009,.013,0xbebaa8);
 for(let i of [-1,1]){
   let e=group(home,'Living room',i*1.38,5.775,.035);
   box(e,0,0,.016,2.182,1.817,.184,0x9c9a8d);
   box(e,0,0,.122,2.077,1.686,.062,0xcedad9);
   box(e,0,0,.163,1.992,1.58,.04,i<0?0xbebcb1:windowGlass);
   if(i<0)for(let j=0;j<22;j++)box(e,0,-.748+j*.071,.198,1.983,.055,.03,0xe4dfd0);
   else for(let j=0;j<4;j++)box(e,.21+j*.19,0,.197,.169,1.56,.017,0xb5c8c6);
   box(e,0,0,.214,.052,1.634,.056,0xddd6c5);
   box(e,0,.942,.206,2.332,.072,.499,0x646670);
   box(e,0,-.914,.376,2.302,.134,.768,0x9e9b91);
   for(let j=-8;j<=8;j++)box(e,j*.135,-.414,.716,.031,.91,.031,0xe9e4da);
   for(let y of [-.844,-.012])box(e,0,y,.716,2.217,.038,.042,0xf3efe4)
 }
 for(let j=0;j<2;j++){
   let o=group(home,'Entry',j?1.39:-1.53,3.257,.005);
   box(o,0,0,0,1.487,.716,.118,0x625b52);
   box(o,0,0,.079,1.351,.586,.029,windowGlass);
   box(o,-.29,0,.1,.597,.595,.018,0x93a9a9);
   box(o,0,.419,.187,1.729,.045,.557,0xb1abab)
 }
 // Frosted rail across the exterior walkway and the exposed water pipe.
 box(home,0,1.742,.435,6.13,.22,1.035,0xbab8a7);
 for(let j=0;j<41;j++)box(home,-3+j*.15,2.317,.931,.046,1.12,.059,0xf5f1e7);
 box(home,0,2.876,.93,6.142,.052,.064,0xebe7dc);
 for(let side of [-1,1])tube(home,[side*2.17,.133,.09],[side*2.17,1.691,.09],.048,0xa8aaa8);
 // At the summit a quiet side lane framed by a traditional timber perimeter wall.
 box(base,0,7.293,9.54,33,.622,5.324,0x878685);
 for(let s of [-1,1]){
  let f=group(base,'Garden fence',s*5.26,7.602,6.29,PI);
  box(f,0,.688,0,6.32,1.41,.176,0x604435);
  for(let j=0;j<47;j++)box(f,-3.075+j*.133,.696,.092,.12,1.281,.065,choose([0x765341,0x7a5a42,0x755644]));
  for(let j of [0,.65,1.27])box(f,0,j,.169,6.27,.065,.11,0x483c34);
  box(f,0,1.437,.04,6.48,.076,.57,0x3d4652).rotation.x=.26
 }
 box(base,0,8.5,12.231,35,2.22,.41,0x9b9581);
}
function addPatina(g) {
  let state=247309;
  const random=()=>((state=Math.imul(1664525,state)+1013904223>>>0)/4294967296);
  const pick=a=>a[Math.floor(random()*a.length)];
  const matte=0x655850,edge=0x958375,bolt=0x968e7f,weld=0x952c25;

  // Worn enamel. Give each tube its own offset and a consistent texel scale,
  // so that a 5.4 m handrail doesn't stretch one scratch over a whole flight.
  const enamel=canvasTex(128,768,(c,w,h)=>{
    const a=c.createImageData(w,h);
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){
      const k=(y*w+x)*4;
      const grain=245+4*Math.sin(PI*x/16+.31*Math.sin(y*.013))+12*(random()-.5);
      a.data[k]=grain+2;a.data[k+1]=grain-2;a.data[k+2]=grain-4;a.data[k+3]=255;
    }
    c.putImageData(a,0,0);
    for(let i=0;i<102;i++){
      let x=random()*w,y=random()*h;
      c.fillStyle=pick(['#75372556','#34262379','#aa795651','#ffffff92']);
      c.beginPath();c.ellipse(x,y,.4+random()*1.32,.6+random()**3*8,random()*.58-.29,0,PI*2);c.fill();
    }
  });
  enamel.wrapS=enamel.wrapT=T.RepeatWrapping;
  rail.map=enamel;rail.roughness=.363;rail.metalness=.143;rail.needsUpdate=true;

  // Weather directly into the outer paving textures. No decal planes or
  // alpha layering on the stair surface. The centre path stays well worn.
  const aged=new Map();
  function dampStone(m,s){
    const id=greyTiles.indexOf(m)+4*(s>0?1:0);
    if(aged.has(id))return aged.get(id);
    const texture=canvasTex(512,256,(c,w,h)=>{
      c.drawImage(m.map.image,0,0,w,h);
      if(s>0){c.translate(w,0);c.scale(-1,1)}
      const band=c.createLinearGradient(9,0,114,0);
      band.addColorStop(0,'#292d1ec1');band.addColorStop(.22,'#3a41336c');
      band.addColorStop(.53,'#54473327');band.addColorStop(1,'#63573a00');
      c.fillStyle=band;c.fillRect(0,0,116,h);
      for(let i=0;i<42;i++){
        const x=14+Math.pow(random(),2)*49,y=random()*h;
        const spread=4+random()*25;
        let patch=c.createRadialGradient(x,y,.03,x,y,spread);
        patch.addColorStop(0,pick(['#5b663445','#353a2939','#523f3237','#96973735']));
        patch.addColorStop(1,'#756d3f00');
        c.fillStyle=patch;c.fillRect(x-spread,y-spread,spread*2,spread*2);
      }
      for(let i=0;i<480;i++){
        let x=12+random()**3*116;
        c.fillStyle=pick(['#5e6c2c94','#48463387','#433f3473','#d9c79572','#76814391']);
        c.fillRect(x,random()*h,.4+random()*2.3,.4+random()*2.5);
      }
    });
    const material=new T.MeshLambertMaterial({map:texture});
    aged.set(id,material);return material;
  }
  // The posts are laid out in equal distances along the incline. Their
  // original trim collars need to sit on the nearest discrete tread.
  function treadAt(z){
    const d=-z,f=clamp(Math.floor((d+.0001)/6),0,2);
    return topY-2.55*f-Math.min(15,Math.ceil((d-f*6-.0001)/stepD))*stepH;
  }
  g.traverse(o=>{
    if(!o.isMesh)return;
    const p=o.position,sgn=Math.sign(p.x),m=o.material;
    if(m===rail&&o.geometry.type==='CylinderGeometry'){
      const uv=o.geometry.attributes.uv,u=random(),v=random();
      const h=o.geometry.parameters.height;
      for(let j=0;j<uv.count;j++)uv.setXY(j,uv.getX(j)+u,uv.getY(j)*h*.788+v);
      uv.needsUpdate=true;
    } else if(m===mat(0x5d504a)){
      p.y=treadAt(p.z)+.031;o.scale.set(.838,.651,.838);
    } else if(m===mat(0x84342e)){
      p.y=treadAt(p.z)+.078;o.scale.set(1.041,1.16,1.041);
    } else if(Math.abs(p.x)>1.55&&greyTiles.includes(m)){
      o.material=dampStone(m,sgn);
    } else if(m===mat(0x787c79)&&Math.abs(o.scale.z-5.455)<.001){
      // Preserve the concrete stringer below the stepped curb blocks.
      p.x=sgn*2.028;p.y-=.184;o.scale.x=.131;
    } else if(m===mat(0x898984)&&Math.abs(o.scale.z-1.236)<.001){
      p.x=sgn*2.028;o.scale.x=.131;
    }
  });
  const finish=group(g,'Stone edges and rail fittings',0,0,0,0);
  const shape=new T.Shape();
  shape.moveTo(0,-.032);shape.lineTo(.136,-.032);shape.lineTo(.136,.117);
  shape.lineTo(.013,.111);shape.lineTo(0,.098);shape.closePath();
  const curb=new T.ExtrudeGeometry(shape,{steps:1,depth:1,bevelEnabled:false});
  const cap=(s,y,z,length)=>{
    const o=geo(finish,curb,1.958*s,y,z-length/2,pick([0x898982,0x8a8880,0x8d8b84,0x878982]));
    o.scale.set(s,1,length);
  };
  const gravel=new T.IcosahedronGeometry(1,0);
  for(let s of [-1,1]){
    for(let f=0;f<3;f++){
      const by=topY-f*2.55,bz=-6*f;
      for(let j=0;j<15;j++){
        const y=by-(j+1)*stepH,z=bz-(j+.5)*stepD;
        cap(s,y,z,.317);
        if(random()<.44){
          // A few grains collect beside the curb, especially at the riser.
          for(let k=0;k<2;k++){
            let x=s*(1.825+.115*random()),r=.003+random()*.006;
            const a=geo(finish,gravel,x,y+r*.226,z+.095+random()*.042,
              pick([0x797262,0x646647,0x6d6858,0xa19a81]));
            a.scale.set(r*1.24,r*.512,r*.879);a.rotation.y=random()*6.28;
          }
        }
      }
      if(f===2)continue;
      const y=by-2.55,z=bz-5.4;
      for(let j=-1;j<=1;j++)cap(s,y,z+j*.4,.397);
      // Shallow, slotted iron covers set into the intermediate landings.
      const x=s*1.769,cz=z+.241;
      box(finish,x,y+.003,cz,.219,.009,.351,0x333939);
      for(const a of [-1,1]){
        box(finish,x+a*.103,y+.009,cz,.014,.008,.346,0x69706a);
        box(finish,x,y+.009,cz+a*.168,.193,.009,.011,0x777873);
      }
      box(finish,x,y+.008,cz,.011,.006,.319,0x545854);
      for(let i=0;i<11;i++)box(finish,x,y+.01,cz+(i-5)*.029,.191,.008,.014,0x797971);
    }
  }
  for(let x of [-1.886,0,1.886])for(let f=0;f<3;f++){
    const by=topY-f*2.55,bz=-f*6;
    for(let j=0;j<=4;j++){
      const z=bz-j*1.2,foot=treadAt(z),center=by-j*.6375;
      // The head of a flight is exactly on a riser, so give the plate a
      // solid toe rather than leaving half its footprint over open space.
      if(!j)box(finish,x,foot-.085,z-.042,.151,.166,.093,granite);
      box(finish,x,foot+.009,z,.137,.018,.137,matte);
      for(let a of [-1,1])for(let b of [-1,1]){
        const dx=x+a*.05,dz=z+b*.05;
        tube(finish,[dx,foot+.017,dz],[dx,foot+.028,dz],.0094,random()<.35?edge:bolt,6);
      }
      tube(finish,[x,center+.876,z],[x,center+.898,z],.0352,weld,10);
      if(j===0||j===4){
        const dir=j===0?-1:1;
        const at=d=>[x,center+.949+dir*d*.53125,z+dir*d];
        tube(finish,at(.048),at(.088),.0388,0xad322a,12);
        tube(finish,at(.087),at(.093),.0394,0x892c26,10);
        const mid=d=>[x,center+.491+dir*d*.53125,z+dir*d];
        tube(finish,mid(.036),mid(.062),.0257,weld,9);
      }
    }
  }
}

function growTerrace(clump,tree){
 const previous=seed;seed=57803;
 const P=[],N=[],C=[],idx=[];
 const sunward=new V(-.37,.93,.04).normalize(),col=new T.Color();
 // Fold and tint each leaf across its central vein. All the small shoots share a single mesh.
 function point(p,n,c,k=1){
  P.push(p.x,p.y,p.z);N.push(n.x,n.y,n.z);
  col.set(c).multiplyScalar(k);
  C.push(Math.min(1,col.r),Math.min(1,col.g),Math.min(1,col.b));
  return P.length/3-1
 }
 function stem(a,b,w,c){
  let s=new V(.45,0,.89).multiplyScalar(w);
  const i=point(a.clone().sub(s),sunward,c,.64);
  point(a.clone().add(s),sunward,c,.87);
  point(b.clone().add(s),sunward,c,1.07);
  point(b.clone().sub(s),sunward,c,.84);
  idx.push(i,i+1,i+2,i,i+2,i+3)
 }
 function leaf(a,d,w,c,lightness,axis=sunward){
  const s=new V().crossVectors(d,axis).normalize();
  let n=new V().crossVectors(s,d).normalize().lerp(sunward,.53).normalize();
  let b=a.clone().addScaledVector(d,.412),tip=a.clone().add(d);
  const i=point(a,n,c,.52*lightness);
  point(b.clone().addScaledVector(s,-w),n.clone().addScaledVector(s,-.34).normalize(),c,.83*lightness);
  point(b.clone().addScaledVector(n,w*.32),n,c,1.08*lightness);
  point(b.clone().addScaledVector(s,w),n.clone().addScaledVector(s,.34).normalize(),c,.69*lightness);
  point(tip,n,c,1.3*lightness);
  idx.push(i,i+1,i+2,i+1,i+4,i+2,i,i+2,i+3,i+2,i+4,i+3)
 }
 const laurel=[0x397754,0x528f46,0x71a344,0x73ac4e,0x568c35];
 const tips=[0x8bbd46,0x9ac951,0xbed75c,0xa9c845,0x82be53];
 function spray(x,y,z,height,angle,bend,fern=false){
  let root=new V(x,y,z),prev=root;
  const path=t=>root.clone().add(new V(Math.cos(angle)*bend*t*t,height*(1.82*t-.82*t*t),Math.sin(angle)*bend*t*t));
  const steps=fern?8:5;
  for(let j=1;j<=steps;j++){
   const t=j/steps,p=path(t);
   stem(prev,p,fern?.0026:.0035,0x678445);prev=p;
   if(j===1)continue;
   let length=(fern?.091:.153)*(1.18-.58*t)*(.84+rnd()*.27);
   for(let sign of [-1,1]){
    const a=angle+sign*(.96+rnd()*.38);
    let d=new V(Math.cos(a),.06+.49*rnd(),Math.sin(a)).multiplyScalar(length);
    leaf(p,d,length*(fern?.16:.31),choose(t>.7?tips:laurel),.73+.31*t)
   }
  }
 }
 function wildflowers(x,y,z,tone){
  for(let i=0;i<3;i++){
   let p=new V(x,y,z),center=p.clone().add(new V((rnd()-.5)*.216,.156+rnd()*.15,(rnd()-.5)*.216));
   stem(p,center,.0023,0x72883b);
   let phase=2*PI*rnd(),r=.017+rnd()*.012;
   for(let j=0;j<5;j++){
    let a=phase+2*PI*j/5;
    const vector=(a,h)=>new V(Math.cos(a),h,Math.sin(a)).multiplyScalar(r);
    let i0=point(center,sunward,0xffbe36);
    point(center.clone().add(vector(a-.49,.43)),sunward,tone);
    point(center.clone().add(vector(a,.29).multiplyScalar(1.2)),sunward,tone);
    point(center.clone().add(vector(a+.49,.41)),sunward,tone);
    idx.push(i0,i0+1,i0+2,i0,i0+2,i0+3)
   }
  }
 }
 // An uneven line of shrubs held behind the planter lip, with pools of new spring growth.
 for(let i=0;i<23;i++){
  let z=-7.91+.394*i,h=.207+.127*Math.cos(z*2.85)+.143*rnd(),x=4.48+.118*rnd();
  clump(x,6.983+h*.59,z,.435,h,.408,21,.412,0,i%3===0?1:0);
  clump(x-.266,6.957+h*.41,z+.073,.312,h*.68,.231,13,.283,0,i%3===0?0:1);
  if(i%4===0)clump(x-.19,6.947+h*1.5,z,.213,.119,.262,10,.228,0);
  for(let j=0;j<3;j++)spray(x-.286,6.907,z+(rnd()-.5)*.4,h*1.53+.12*rnd(),PI+(rnd()-.5)*2,.174+rnd()*.223);
 }
 for(let [x,h] of [[5.81,.31],[6.312,.54],[7.914,.418]]){
  clump(x,6.916+h*.56,-7.682,.267,h*.59,.262,24,.286,0,1);
  for(let j=0;j<4;j++)spray(x,6.878,-7.682,h+.086,1.57*j,.179);
  if(x!==6.312)wildflowers(x,6.89+h*.85,-7.68,0xffdf93)
 }
 // Trails group near the dividers, leaving broad patches of reflected sky visible.
 const face=new V(-.86,.51,0).normalize();
 for(let [z0,drop] of [[-7.91,.87],[-7.65,.47],[-6.36,.61],[-5.17,1.42],[-4.95,.79],[-4.76,.65],[-3.37,.52],[-2.16,1.04],[-1.87,.68],[-.35,.86],[.72,.51]]){
  let phase=6.28*rnd(),steps=Math.ceil(drop/.088),prev=new V(4.243,7.071,z0);
  for(let j=0;j<=steps;j++){
   let t=j/steps,y=7.059-t*drop;
   let x=4.011+.168*Math.exp(-26*t)-Math.max(0,6.51-y)*.863;
   let p=new V(x,y,z0+.046*Math.cos(phase+5.5*t));
   stem(prev,p,.005,0x567333);prev=p;
   for(let s of [-1,1]){
    let r=(.123+.045*rnd())*(1.13-.48*t);
    leaf(p,new V(-.52,-.65,s*(.45+rnd()*.36)).multiplyScalar(r),r*.39,choose(j%4===0?tips:laurel),.79+.21*rnd(),face)
   }
   if(j%3===0&&t<.8)clump(x-.017,y,p.z,.079,.084,.14,4,.204,0,1)
  }
 }
 // The garden strip follows both the sloping treads and their flat landings.
 for(let i=0;i<27;i++){
  const z=-8.178+i*.359,y=heightOnStairs(z);
  let h=.206+.11*Math.sin(z*2.2)+.14*rnd();
  clump(2.886,y+h*.33,z,.348,h,.377,19,.343,0,i%3===1?1:2);
  clump(2.518,y+.069,z-.08,.201,.139,.237,11,.229,0,i%3);
  if(i%2===0){
   for(let j=0;j<4;j++)spray(2.575,y-.084,z,.236+rnd()*.273,j*1.65+.5,.158+rnd()*.143,true)
  }
  if(i%6===1||i%6===2){
   let x=2.69+.129*rnd(),h2=h+.13;
   clump(x,y+h2*.62,z,.314,h2*.57,.3,18,.288,0,1);
   for(let k=0;k<3;k++){
    let a=2.1*k,r=.092+rnd()*.05;
    clump(x+.153*Math.sin(a),y+h2+.058*rnd(),z+.151*Math.cos(a),r,r*.74,r,9,r*1.16,2)
   }
  }else if(i%3!==0)wildflowers(2.429,y+.04,z,choose([0xfff3b8,0xfff5e5,0xffc987]))
 }
 const geom=new T.BufferGeometry();
 for(let [name,values] of [['position',P],['normal',N],['color',C]])geom.setAttribute(name,new T.Float32BufferAttribute(values,3));
 geom.setIndex(idx);
 const m=new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true});
 m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal *= faceDirection;')};
 let details=new T.Mesh(geom,m);details.name='Hillside garden · sunlit shoots';greens.add(details);
 seed=previous
}

// Layering five-petalled flowers and young leaves within each spray keeps
// the tips sparse without letting a straight card edge show through.
function paintSpray(pink){
 const saved=seed;seed=pink?7012:1881;
 const tex=canvasTex(768,768,c=>{
 c.scale(1.5,1.5);c.translate(256,256);c.lineCap='round';
 function disk(x,y,r,clr){
   c.fillStyle=clr;c.beginPath();c.arc(x,y,r,0,2*PI);c.fill()
 }
 function flower(x,y,r,light,tilt){
   c.save();c.translate(x,y);c.rotate(PI*rnd());c.scale(r,r*tilt);
   const tint=c.createRadialGradient(0,0,.09,0,0,.97);
   tint.addColorStop(0,'#ff8ea8');tint.addColorStop(.51,'#ffdee5');
   tint.addColorStop(1,'#fffef8');
   for(let j=0;j<5;j++){
    c.rotate(PI*.4+.05*(rnd()-.5));
    c.beginPath();c.moveTo(0,.01);c.bezierCurveTo(-.22,.19,-.58,.8,-.13,1.0);
    c.quadraticCurveTo(-.064,1.04,0,.875);c.quadraticCurveTo(.14,1.135,.277,.895);
    c.bezierCurveTo(.46,.585,.149,.16,0,.01);
    c.fillStyle=tint;c.fill();c.strokeStyle='#fffdf7a6';c.lineWidth=.031;c.stroke();
    c.beginPath();c.moveTo(.013,.11);c.lineTo(-.06,.47);c.strokeStyle='#fa719b79';c.lineWidth=.04;c.stroke();
    c.beginPath();c.moveTo(.01,.08);c.lineTo(.08,.32);c.lineWidth=.021;c.strokeStyle='#fff8b8';c.stroke();
    disk(.08,.32,.044,'#fff5bf')
   }
   disk(.015,.02,.11,'#d65783');
   c.restore()
 }
 function leaf(x,y,angle,l){
   c.save();c.translate(x,y);c.rotate(angle);c.scale(l*(.75+.42*rnd()),l);
   const n=145+Math.floor(rnd()*100);
   const grad=c.createLinearGradient(-.38,0,.38,0);
   grad.addColorStop(0,'rgb('+n+','+n+','+n+')');grad.addColorStop(.48,'rgb('+n+','+n+','+n+')');
   grad.addColorStop(.5,'#ffffff');grad.addColorStop(1,'#cecece');
   c.fillStyle=grad;c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-.35,.37,-.23,.71,.056,1.18);c.bezierCurveTo(.3,.78,.36,.244,0,0);c.fill();
   c.beginPath();c.moveTo(0,0);c.lineTo(.043,.935);c.lineWidth=.02;c.strokeStyle='#fffffbb9';c.stroke();c.restore()
 }
 let draw=[];
 for(let j=0;j<11;j++){
   let a=j*2.398+.33*rnd(),L=112+94*rnd(),x=Math.cos(a)*L,y=Math.sin(a)*L;
   c.strokeStyle=pink?'#8e5856':'#958467';c.lineWidth=1.7;c.beginPath();c.moveTo(0,7);c.quadraticCurveTo(x*.44-14,y*.62,x,y);c.stroke();
   for(let b=0;b<12;b++){
     let k=.19+.83*(b+rnd())/12,xx=x*k+(rnd()-.5)*34,yy=y*k+(rnd()-.5)*44;
     let r=12+21*rnd(),s=b%2?1:-1;
     if(pink){
       if(rnd()<.09){disk(xx,yy,r*.33,'#ffc3d4');continue}
       draw.push([xx,yy,Math.min(r,244-Math.hypot(xx,yy)),.87+.13*rnd(),.45+.55*rnd()])
     }else leaf(xx,yy,a-PI*.5+s*(.43+.72*rnd()),Math.min(19+rnd()*36,(248-Math.hypot(xx,yy))*.82))
   }
 }
 for(let b of draw)flower(...b)
 });
 seed=saved;return tex
}

let treeMat,greenColor,flowerColor,season=0,foliageMesh,windTime={value:0};
function sow(){
 seed=3354;
 const maps=[paintSpray(false),paintSpray(true)],leaves=[[],[],[]],cLeaf=new T.Color(),cFlower=new T.Color();
 function clump(x,y,z,rx,ry,rz,count,scale,kind=0,forest=0){
  let shape=leaves[kind];
  for(let i=0;i<Math.ceil(count*.72);i++){
    let a=rnd()*PI*2,b=Math.acos(2*rnd()-1),r=.18+.836*Math.cbrt(rnd());
    let dx=Math.sin(a)*Math.sin(b),dz=Math.cos(a)*Math.sin(b),dy=Math.cos(b);
    let cx=x+rx*dx*r,cy=y+ry*dy*r,cz=z+rz*dz*r;
    let e=(.69+.57*rnd())*scale,c=choose([0x85b845,0x6ba03d,0xb6d64f,0x86c942,0x529542,0x69a63e,0xa6cf43]);
    if(forest===1)c=choose([0x2b8056,0x518f37,0x39875b,0x629d3a,0xa3cd53]);
    if(forest===2)c=choose([0x517e39,0x216953,0x347752,0x50914d,0x36794c]);
    if(kind===2)c=choose([0xa1affb,0xd6e2ff,0xc494de,0x85a7f9,0xbbb1ef]);
    let sun=clamp(.78+dy*r*.43+.24*rnd()-.18*dx-.15*dz,.31,1.36);
    cLeaf.set(c).multiplyScalar(sun);cFlower.set(choose([0xffe8f8,0xfff3f9,0xffbcd5,0xffdae6,0xffc6e9])).multiplyScalar(.39+sun*.62);
    const n=new V(dx+.51*(rnd()-.5),dy+.075+rnd()*.26,dz+.51*(rnd()-.5)).normalize();
    const u=new V(n.z,0,-n.x).normalize().multiplyScalar(e*.5),v=new V().crossVectors(n,u);
    const spin=(cx*30.32+dy*9.28)%6.28;u.applyAxisAngle(n,spin);v.applyAxisAngle(n,spin);
    const col=cLeaf.toArray(),pink=cFlower.toArray();
    shape.push({pt:new V(cx,cy,cz),n,u,v,col,pink})
  }
 }
 function tree(x,y,z,h,scale,cherry=false){
  const garden=x===7.04;
  const tea=choose([0x51413a,0x48403a,0x584234]);
  function trunk(a,b,r,r2){tube(greens,a,b,r,tea,8,r2)}
  let foot=[x,y-.16,z],joint=[x+.14*scale,y+h*.31,z-.12*scale],fork=[x-.13*scale,y+h*.53,z+.159*scale];
  if(garden){joint=[x-.058,y+h*.21,z+.157];fork=[x+.258,y+h*.432,z+.108]}
  trunk(foot,joint,.247*scale,.18*scale);trunk(joint,fork,.18*scale,.141*scale);
  for(let i=0;i<8;i++){
    let angle=i*2.4,rad=scale*(.42+rnd()*.8),bend=[fork[0]+Math.cos(angle)*rad,y+h*(.599+rnd()*.19),fork[2]+Math.sin(angle)*rad];
    const start=i%3?fork:joint;
    bend[1]+=.37*scale*Math.sin(i*2.75-.61);
    if(garden){bend[1]-=.155;bend[0]+=.169;bend[2]+=.35;}
    let knot=[(start[0]+bend[0])*.5+scale*.163*Math.sin(1.1+i*2.34),(start[1]+bend[1])*.5,(start[2]+bend[2])*.5+scale*.112*Math.sin(i+2)];
    trunk(start,knot,.118*scale,.089*scale);trunk(knot,bend,.093*scale,.057*scale);
    for(let j=0;j<3;j++){
     let ang=angle+(j-1)*.855,r=scale*(.51+.87*rnd()),p=[bend[0]+Math.cos(ang)*r,bend[1]+scale*(.59+1.06*rnd()),bend[2]+Math.sin(ang)*r];
     if(garden){p[0]+=.31*Math.cos(ang);p[1]+=.27*Math.cos(i*1.78-1.062)-.16;p[2]+=.29*Math.sin(ang);}
     let br=[(p[0]+bend[0])*.5,p[1]-.35*scale,(p[2]+bend[2])*.5];trunk(bend,br,.055*scale,.033*scale);trunk(br,p,.034*scale,.011*scale);
     if(garden||(cherry&&i%2===0&&z> -11)){
       let state=seed;
       const start=[p[0]+Math.cos(ang)*.44*scale,p[1]-.23*scale,p[2]+Math.sin(ang)*.44*scale];
       trunk(br,start,.018*scale,.009*scale);
       let last=start;let drops=garden?3+i%3:2+j;
       for(let a=0;a<drops;a++){
         let step=[last[0]+Math.cos(ang)*(.16-a*.026)*scale,last[1]-scale*(.13+.038*a),last[2]+Math.sin(ang)*(.19-a*.029)*scale];
         trunk(last,step,.008*scale,.005*scale);last=step;
         clump(...step,.17*scale,.14*scale,.18*scale,4,(.48-.043*a)*scale,1,i%2)
       }
       seed=state
     }
     clump(...p,scale*(.71+.5*rnd()),scale*.687,scale*.88,25,scale*.922,cherry?1:0,i%2)
    }
  }
 }
 tree(-3.78,7.78,-3.97,5.57,1.26,true);
 tree(-3.584,7.78,2.73,6.58,1.455,true);
 tree(2.96,7.63,4.66,6.51,1.077,true);
 tree(-3.37,5.51,-10.197,4.13,.97,true);
 tree(2.494,1.428,-15.06,3.26,.565,true);
 tree(4.3,7.66,2.6,4.965,1.165,true);
 // The far planter has a young weeping cherry.
 tube(greens,[7.04,6.527,-6.823],[7.04,6.94,-6.823],.31,0x95684f,14,.443);
 tube(greens,[7.04,6.916,-6.823],[7.04,6.979,-6.823],.464,0xb49472,14);
 tree(7.04,6.962,-6.823,2.73,.573,true);
 tree(-4.183,7.74,-5.8,3.49,.895,true);
 for(let j=0;j<9;j++){
   clump(-3.09,8.117,-6+j*.729,.711,.556,.845,28,.57,0,2);
   clump(-3.246,10.808,-6+j*.862,1.075,.628,.843,32,.775,1)
 }
 tree(-6.44,7.61,-6.5,6.5,1.34);
 for(let i=0;i<13;i++){
   let z=-6.6+i*.677;
   let yy=7.927;
   clump(-2.611,yy,z,.422,.219,.523,16,.37,0,2)
 }
 if(typeof growTerrace==='function')growTerrace(clump,tree);
 for(let i=0;i<28;i++){
  let z=-16.14+rnd()*9.694,h=z>-8.83?6.78:z>-11.57?5.49:z>-14?4.1:2.74;
  clump(-2.655,h+.14,z,.514,.344,.737,18,.41,0,1);
  if(i%4===0)clump(-2.454,h+.44,z,.296,.171,.285,11,.23,2)
 }
 for(let i=0;i<27;i++){
  let s=rnd()>.5?1:-1,z=-19.1-rnd()*30;
  if((s===-1&&z>-21)||Math.abs(z+26)<1)continue;
  let x=2.224*s;
  tube(greens,[x,0,z],[x,.454,z],.186,choose([0xa6563f,0xd6b296,0x5a7568]),9,.241);
  clump(x,.69,z,.337,.517,.387,13,.416,0,i%3)
 }
 for(let i=0;i<4;i++)for(let s of [-1,1])tree((8.37+rnd()*1.72)*s,0,-15.61-i*6.8,6.8+rnd()*2.92,.78,i%4===1);
 for(let i=-4;i<=4;i++)tree(2.978*i+1.51,7.9,12+rnd()*2.5,3.219+rnd()*2.35,.86,i%2===0);
 // Hydrangeas bloom next to the steps.
 for(let i=0;i<10;i++){
  let z=-14.34+i*.49,y=z<-14.2?1.45:z<-12.4?2.91:4.41;
  clump(2.371,y+.175,z,.45,.358,.51,28,.32,0,1);
  if(i%2)clump(2.194,y+.416,z,.165,.17,.217,9,.229,2)
 }
 for(let i=0;i<45;i++){
   let x=-13.+i*.61;
   clump(x,7.947,11.15,.571,.375,.561,20,.371,0,i%3);
   if(i%3===1)clump(x,8.19,10.969,.27,.204,.234,12,.193,2)
 }
 for(let i=0;i<16;i++){
    const x=2.69+rnd()*2.07,z=1.91+3.55*rnd();
    clump(x,7.855,z,.353,.213,.417,16,.339,0,i%3);
    if(i%3===2)clump(x,8.027,z,.172,.151,.192,9,.17,2)
 }
 // The street cherry hangs over the middle landing, then turns green.
 let keep=seed;seed=4021;
 for(let j=0;j<4;j++){
  const home=[-3.46,7.72,-10.19],elbow=[-2.21,8.13+j*.141,-10.62+j*.44],tip=[-.71-.245*j,8.14+j*.211,-11.48+j*.715];
  tube(greens,home,elbow,.067,0x483934,7,.038);tube(greens,elbow,tip,.04,0x493b37,7,.012);
  for(let i=0;i<6;i++){
   const u=i/6,c=elbow.map((a,k)=>lerp(a,tip[k],u));
   const b=[c[0]+.44*rnd(),c[1]+.57*rnd(),c[2]+.49*(rnd()-.5)];
   tube(greens,c,b,.014,0x594138,6,.004);clump(...b,.397,.218,.318,19,.456,1,i%2)
  }
 }
 for(let j=0;j<18;j++){
   const side=Math.floor(j/6),z=1.55-(j+.15)*.27,top=9.75-.055*side-(side===2?.61:0);
   clump(2.338,top+.13,z,.354,.17+.17*rnd(),.282,12,.364,0,1);
   if(j%4===0)for(let k=0;k<4;k++)clump(2.085,top+.09-.089*k,z+.043*Math.cos(k),.124,.14,.14,6,.197-.026*k,0,1)
 }
 seed=keep;leaves.forEach((list,k)=>{
  let P=[],N=[],UV=[],C=[],CP=[],indices=[];
  for(let {pt,n,u,v,col,pink} of list){
   let off=P.length/3;
   for(let [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){
     let p=pt.clone().addScaledVector(u,a).addScaledVector(v,b);
     P.push(...p.toArray());UV.push(a*.5+.5,b*.5+.5);C.push(...col);CP.push(...pink);
     N.push(...new V(.55*n.x,.8+.28*n.y,.53*n.z).normalize().toArray())
   }
   indices.push(off,off+1,off+2,off,off+2,off+3)
  }
  const geo=new T.BufferGeometry();
  for(let [name,data] of [['position',P],['normal',N],['uv',UV],['color',C]])geo.setAttribute(name,new T.Float32BufferAttribute(data,name==='uv'?2:3));
  geo.setIndex(indices);
  let m=new T.MeshLambertMaterial({map:maps[k===2?1:0],side:T.DoubleSide,alphaTest:.31,vertexColors:true});
  m.onBeforeCompile=s=>{
   s.uniforms.gust=windTime;
   s.vertexShader='uniform float gust;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed.x+=0.032*sin(gust*1.7+position.x*1.1+position.z*.78+position.y*.69)*uv.y;transformed.z+=.014*cos(gust*2.+position.x+position.y*1.55);');
   s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal *= faceDirection;')
  };
  m.userData.spray=k+1;
  let o=new T.Mesh(geo,m);o.name=['Evergreen','Cherry canopy','Hydrangeas'][k];greens.add(o);
  if(k===1){treeMat=m;foliageMesh=o;greenColor=geo.attributes.color;flowerColor=new T.Float32BufferAttribute(CP,3)}
 });
 treeMat.userData.maps=maps
}
function locationDetails(){
 const preserve=seed;seed=99078;
 const cast=group(base,'坂上 / Board-formed concrete',0,0,0);
 // Form tie pits and vertical rain streaks in the upper retaining wall, as in the photographs.
 const aging=canvasTex(1152,1024,(c,w,h)=>{
   c.fillStyle='#b8b5ac';c.fillRect(0,0,w,h);
   for(let k=0;k<6;k++){
    const m=4<<k,cv=document.createElement('canvas');cv.width=m*2;cv.height=m;
    const cc=cv.getContext('2d'),a=cc.createImageData(cv.width,cv.height);
    for(let i=0;i<a.data.length;i+=4){let g=rnd()*254;a.data[i]=g;a.data[i+1]=g;a.data[i+2]=g;a.data[i+3]=255}
    cc.putImageData(a,0,0);c.globalAlpha=.13-.011*k;c.drawImage(cv,0,0,w,h);
   }
   c.globalAlpha=1;
   for(let k=0;k<390;k++){
    let x=rnd()*w,y=h*(.04+rnd()*.86),v=c.createLinearGradient(0,0,0,y);
    v.addColorStop(0,'rgba(32,40,41,'+(.02+rnd()*.12)+')');v.addColorStop(1,'rgba(43,50,42,0)');
    c.fillStyle=v;c.fillRect(x,0,1+rnd()*7,y)
   }
   for(let x of [144,431,721,1008])for(let y of [158,501,848]){
    c.fillStyle='#d5d2bd';c.beginPath();c.arc(x,y+2.4,6,0,2*PI);c.fill();
    c.fillStyle='#5c5e61';c.beginPath();c.arc(x,y,6.2,0,2*PI);c.fill();
    c.fillStyle='#86827b';c.beginPath();c.arc(x+1,y+1.8,4.7,0,2*PI);c.fill()
   }
 });
 const cement=new T.MeshLambertMaterial({map:aging});
 for(let j=0;j<3;j++){
   let z=1.72-(j+.5)*1.61,top=9.79-.055*j-(j===2?.61:0);
   let start=heightOnStairs(z-.81)-.18;
   box(cast,2.263,(top+start)*.5,z,.265,top-start,1.61,0x858680);
   for(let y=top;y>start;y-=1.428){
    let h=Math.min(y-start,1.428);
    plane(cast,2.128,y-h*.5,z,1.602,h-.009,cement).rotation.y=-PI/2
   }
   box(cast,2.27,top+.034,z,.334,.068,1.609,0xb7b5a5);
   box(cast,2.119,top-.035,z,.029,.038,1.61,0x766f67);
 }
 // High service lines cross the shrine and converge beyond the first utility pole.
 for(let i=0;i<3;i++){
  let span=p=>[.86+i*.31-(3.018+i*.31)*p,14.14+.137*i-(3.53+.137*i)*p-3.6*p*(1-p),5.5-p*23.094];
  for(let j=0;j<24;j++)tube(poles,span(j/24),span((j+1)/24),i===1?.014:.008,0x19232b,6)
 }
 // New pale balcony grille and timber-backed house number by the entrance at the foot.
 const g=group(base,'Foot of the hill',0,0,0);
 for(let z of [-16.13,-16.93,-17.71]){
  box(g,2.115,.71,z,.087,1.30,.083,0xece6cf);
  box(g,2.115,.109,z,.153,.217,.181,0x9a978c);
  box(g,2.115,1.367,z,.103,.05,.114,0xfff5d7)
 }
 for(let j=0;j<14;j++)box(g,2.115,.72,-16.18-j*.112,.034,1.12,.037,0xe7ebde);
 for(let y of [1.3,.159])box(g,2.115,y,-16.92,.062,.075,1.62,0xe7e6cf);
 const sign=new T.MeshLambertMaterial({map:canvasTex(256,760,(c,w,h)=>{
  c.fillStyle='#146065';c.fillRect(0,0,w,h);c.strokeStyle='#bfe1d4';c.lineWidth=5;c.strokeRect(9,9,w-18,h-18);
  ink(c,'新宿区',127,75,51,'#e5eadc',197);
  [...'須賀町'].forEach((ch,i)=>ink(c,ch,128,212+147*i,128,'#fcf5df',186));
  ink(c,'６',128,668,121,'#fcf5df',151)
 })});
 box(g,2.581,1.59,-21.918,.074,.432,.149,0x574639);
 plane(g,2.542,1.59,-21.918,.136,.401,sign).rotation.y=-PI/2;
 // A shaded cluster of pots below the sill, with gently cupped leaves.
 for(let [x,z,h] of [[2.26,-21.79,.29],[2.295,-22.12,.216],[2.316,-21.38,.282],[2.287,-17.82,.195]]){
   let terra=choose([0xcb7148,0x824633,0x598381,0xc6936b]);
   tube(g,[x,.023,z],[x,h,z],h*.39,terra,20,h*.56);
   tube(g,[x,h-.043,z],[x,h,z],h*.611,terra,20);
   tube(g,[x,h,z],[x,h+.006,z],h*.506,0x392920,20);
   for(let k=0;k<47;k++){
     let a=2.4*k,reach=(.22+rnd()*.67)*h,b=h+rnd()*h*1.85;
     let p=[x+Math.sin(a)*reach,b+.017,z+Math.cos(a)*reach];
     tube(g,[x,h,z],p,.0032,0x46682c,4);
     let q=ball(g,...p,.031,.017,.077,choose([0x397940,0x3f874d,0x88af50,0x8bc35a,0x517638]),6);
     q.rotation.set(-.06-.576*rnd(),a,.3*rnd(),'YXZ')
   }
 }
 seed=preserve;
}

stairRun();gardenWalls();neighborhood();sow();gardenEntry();locationDetails();addPatina(hill);
treeMat.map=treeMat.userData.maps[1];foliageMesh.geometry.setAttribute('color',flowerColor);
return {windTime,greenColor,flowerColor,treeMat,foliageMesh}
};