"""Bake the two station eras for WebGL from norio/tokyo-platform (MIT).
Uses only the model generators, character-free train, signs & CC0 textures.

From the project root, install Python playwright, zstandard, a local Chrome,
and run npm install --prefix android/build/stationwork esbuild@0.25.12 three@0.170.0
then python tools/station.py path/to/tokyo-platform
"""
from pathlib import Path
import base64, json, struct, subprocess, sys, zstandard
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'android/build/stationwork'
SOURCE=Path(sys.argv[1]).resolve()
EXPORT=WORK/'bake'
EXPORT.mkdir(parents=True,exist_ok=True)
OUT=ROOT/'game/realms'
OUT.mkdir(exist_ok=True)

def save(name,text):
    (EXPORT/name).write_text(text,encoding='utf8')
def b64(data):
    return base64.b64encode(data).decode()
def read(name):
    return (SOURCE/'src'/f'{name}.ts').read_text(encoding='utf8')
for name in ('model canopy deck station rails city batch afterCity afterStation afterRails '
             'roofDecay overgrowth wildTrees relics cityAtlas cityStreet parts surface leafAtlas '
             'rubble wreck railsArt railsGates railsTrack stationArt stationCoffee stationDrinks '
             'stationSigns pond').split():
    save(name+'.ts',read(name))
# Keep the CPU shoreline function. No WebGPU renderer, tracking or avatar code.
water=read('waterline')
save('waterline.ts','export const trackLevel=-.5,puddleLevel=.008\n'+
     water[water.index('const {sin,cos,abs'):water.index('export async function bankTexture')])
save('startup.ts','export const yieldPage=async()=>{}')
train=read('train')
save('train.ts',train[:train.index("import { compressCanvases")]+
     'const trainLength=240\n'+train[train.index('const silver='):train.index('export async function passingTrain')]+
     'export async function cars(){\n'+train[train.index('  const root=new T.Group()',train.index('export async function passingTrain')):train.index('  const cars=await batchScene(root)')]+'return batchScene(root)}')
save('stationPrint.ts',read('stationPrint').replace(".setPath(import.meta.env.BASE_URL + 'station/')","")
     .replace("'train.webp'","window.signs.train").replace("'ramen.webp'","window.signs.ramen"))
# Reduce rounded trim and small fasteners for mobile screens.
save('parts.ts',read('parts').replace('new RoundedBoxGeometry(w,h,d,1,radius)',
    '(radius<.026?new T.BoxGeometry(w,h,d):new RoundedBoxGeometry(w,h,d,1,radius))')
    .replace('new T.SphereGeometry(1, 12, 8)','new T.SphereGeometry(1, 8, 5)'))
save('bake.ts',"""import * as T from 'three'
import {buildModel,futureModel} from './model'
import {batchScene,setMaxAtlasSize} from './batch'
import {cars} from './train'
import {obstacles} from './parts'
import {pondPlants} from './pond'
import {loadSurfaces} from './surface'
import {waterMargin} from './waterline'
window.bake=async mode=>{
 setMaxAtlasSize(4096);
 await loadSurfaces(async name=>{
   const t=new T.Texture();t.name=name;t.wrapS=t.wrapT=T.RepeatWrapping;return t
 });
 const boxes=[];
 let mesh;
 if(mode==='train')mesh=await cars();
 else{
   const raw=await buildModel();
   raw.updateMatrixWorld(true);
   raw.traverse(o=>{
     if(!o.isMesh||o.geometry.type!=='BoxGeometry')return;
     const box=new T.Box3().setFromObject(o),a=box.min,b=box.max;
     if(b.x-a.x<3||b.z-a.z<3||b.z-a.z>50||b.x-a.x>50)return;
     if(a.y<-6&&b.y>-3)boxes.push([a.x,a.z,b.x,b.z,b.y]);
     else if(Math.min(Math.abs(a.x),Math.abs(b.x))>16&&b.y>-3&&b.y-a.y<.27&&b.y-a.y>.16&&b.x-a.x>6)
       boxes.push([a.x+.18,a.z+.2,b.x-.18,b.z-.2,b.y])
   });
   if(mode==='future'){
     mesh=await futureModel(raw);
     pondPlants(mesh)
   }else mesh=await batchScene(raw);
 }
 mesh.updateMatrixWorld(true);
 let v=0,i=0,n=0,inst=0,maps=new Set();
 mesh.traverse(o=>{
   if(o.isMesh){
     v+=o.geometry.attributes.position.count;
     i+=o.geometry.index.count;
     n++;if(o.isInstancedMesh)inst++;
     if(o.material.map)maps.add(o.material.map)
   }
 });
 console.log(mode+' '+JSON.stringify({v,i,n,inst,maps:maps.size,boxes:boxes.length,obstacles:obstacles.length}));
 const header={boxes,obstacles,textures:[],parts:[]},chunks=[];
 const canvases=new Map();
 function tex(map){
   if(!map)return null;
   if(!map.image)return map.name;
   if(!canvases.has(map)){
     const scale=Math.min(1,1600/Math.max(map.image.width,map.image.height));
     const c=document.createElement('canvas');
     c.width=Math.max(1,Math.round(map.image.width*scale));
     c.height=Math.max(1,Math.round(map.image.height*scale));
     const ctx=c.getContext('2d');ctx.imageSmoothingQuality='high';
     ctx.drawImage(map.image,0,0,c.width,c.height);
     const index=header.textures.length;
     header.textures.push([c.toDataURL('image/webp',.9),map.wrapS,map.wrapT,map.flipY]);
     canvases.set(map,index)
   }
   return canvases.get(map)
 }
 function push(arr){
   chunks.push(arr);
   const pad=arr.byteLength%4;if(pad)chunks.push(new Uint8Array(4-pad))
 }
 for(const o of mesh.children){
   if(!o.isMesh)continue;
   const g=o.geometry,m=o.material,a=g.attributes,n=a.position.count,idx=g.index.array;
   if(!a.normal)g.computeVertexNormals();
   const normal=new Int8Array(3*n);
   const colors=(a.color&&m.vertexColors)?new Uint8Array(3*n):null;
   const uv=(a.uv&&m.map)?a.uv.array:null;
   const pos=a.position.array;
   for(let j=0;j<n;j++){
     const k=j*3;
     normal[k]=Math.round(a.normal.getX(j)*127);
     normal[k+1]=Math.round(a.normal.getY(j)*127);
     normal[k+2]=Math.round(a.normal.getZ(j)*127);
     if(colors){
       colors[k]=Math.round(Math.min(1,a.color.getX(j))*255);
       colors[k+1]=Math.round(Math.min(1,a.color.getY(j))*255);
       colors[k+2]=Math.round(Math.min(1,a.color.getZ(j))*255)
     }
   }
   const delta=new Int16Array(idx.length);
   let last=0,wide=false;
   for(let j=0;j<idx.length;j++){
     let step=idx[j]-last;
     if(Math.abs(step)>32767)wide=true;
     delta[j]=step;last=idx[j]
   }
   push(pos);push(normal);
   if(colors)push(colors);
   if(uv)push(uv);
   push(wide?new Uint32Array(idx):delta);
   if(o.isInstancedMesh)push(o.instanceMatrix.array.subarray(0,o.count*16));
   header.parts.push({n,count:idx.length,wide,hasColor:!!colors,hasUV:!!uv,instances:o.isInstancedMesh?o.count:0,
     matrix:o.matrixWorld.toArray(),map:tex(m.map),color:m.color.toArray(),opacity:m.opacity,
     glow:m.emissiveIntensity&&m.emissive?.getHex()?Math.min(1.3,m.emissiveIntensity):0,
     transparent:m.transparent,cut:m.alphaTest,side:m.side,offset:m.polygonOffsetUnits,finish:m.userData.finish||''})
 }
 if(mode==='future'){
   const edge=new Uint8Array(128*1728);
   for(let i=0;i<edge.length;i++)edge[i]=Math.min(255,Math.max(0,128+waterMargin((i%128+.5)/128*8.5-4.25,(Math.floor(i/128)+.5)/16-54)*462));
   push(edge)
 }
 const h=new TextEncoder().encode(JSON.stringify(header));
 const data=new Blob([new Uint32Array([h.length]),h,new Uint8Array((4-h.length%4)%4),...chunks]);
 const packed=await new Response(data.stream().pipeThrough(new CompressionStream('gzip'))).blob();
 window.encoded=await new Promise(res=>{let r=new FileReader();r.onload=()=>res(r.result.split(',')[1]);r.readAsDataURL(packed)});
 return [window.encoded.length,packed.size,data.size]
};
""")
subprocess.run(['node','-e',"require('esbuild').buildSync({entryPoints:['bake.ts'],outfile:'bundle.js',bundle:true,platform:'browser'})"],cwd=EXPORT,check=True)
with sync_playwright() as pw:
    chrome=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--ignore-gpu-blocklist'])
    for mode in ['train','koenji','future']:
        g=chrome.new_page()
        g.on('console',lambda m:print(m.text[:1000],flush=True))
        g.on('pageerror',lambda e:print(str(e)[:650]))
        g.add_script_tag(path=str(EXPORT/'bundle.js'))
        g.evaluate('d=>{window.signs=d}',{n:'data:image/webp;base64,'+b64((SOURCE/f'public/station/{n}.webp').read_bytes()) for n in ['train','ramen']})
        built=g.evaluate('mode=>bake(mode)',mode)
        print(mode,'packed bytes, raw bytes',built[1:])
        with (OUT/f'station-{mode}.bin').open('wb') as f:
            for offset in range(0,built[0],2**21):
                f.write(base64.b64decode(g.evaluate('n=>encoded.slice(n,n+2097152)',offset)))
        g.close()
    # Decode a 512px mip directly with a desktop WebGL2 BPTC sampler. Handsets
    # receive only a compact WebP atlas and need no BC7 or WebGPU support.
    page=chrome.new_page()
    tiles={}
    for name in ['asphalt_02','concrete_floor','concrete_floor_worn_001','corrugated_iron','ballast']:
        data=(SOURCE/f'public/textures/{name}.ktx2').read_bytes()
        assert struct.unpack_from('<I',data,12)[0]==146
        side=struct.unpack_from('<I',data,20)[0]
        level=(side//512).bit_length()-1
        pos,size,raw=struct.unpack_from('<QQQ',data,80+24*level)
        blocks=zstandard.ZstdDecompressor().decompress(data[pos:pos+size],max_output_size=raw)
        assert len(blocks)==512*512
        tiles[name]=page.evaluate('''data=>{
          const c=document.createElement('canvas');c.width=c.height=512;
          const gl=c.getContext('webgl2',{alpha:false}),ext=gl.getExtension('EXT_texture_compression_bptc');
          if(!ext)throw Error('BC7 texture support required on the build machine');
          const p=gl.createProgram();
          function attach(type,code){
            const sh=gl.createShader(type);
            gl.shaderSource(sh,'#version 300 es\\n'+code);
            gl.compileShader(sh);
            if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
            gl.attachShader(p,sh)
          }
          attach(gl.VERTEX_SHADER,'out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}');
          attach(gl.FRAGMENT_SHADER,'precision highp float;in vec2 uv;uniform sampler2D tex;out vec4 col;void main(){col=vec4(texture(tex,uv).rgb,1.);}');
          gl.linkProgram(p);gl.useProgram(p);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
          gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
          gl.compressedTexImage2D(gl.TEXTURE_2D,0,ext.COMPRESSED_RGBA_BPTC_UNORM_EXT,512,512,0,Uint8Array.from(atob(data),c=>c.charCodeAt(0)));
          gl.drawArrays(gl.TRIANGLES,0,3);
          if(gl.getError())throw Error('Station texture transcode failed');
          return c.toDataURL('image/webp',.85)
        }''',b64(blocks))
    (OUT/'station-surfaces.bin').write_text(json.dumps(tiles),encoding='utf8')
    page.close()
    chrome.close()
