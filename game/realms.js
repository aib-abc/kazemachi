// On Android the embedded HTTPS origin reads the individual archive entries.
// The single-file edition exposes the same data on demand from base64.
window.realmBytes=async path=>{
  if(window.localAssets?.realms){
    const blocks=localAssets.realms[path];
    if(!blocks)throw Error('未找到场景 '+path);
    const out=new Uint8Array(blocks.reduce((n,b)=>n+b.length*3/4,0));
    let i=0;
    for(const block of blocks){
      const chunk=atob(block);
      for(let n=0;n<chunk.length;n++)out[i++]=chunk.charCodeAt(n);
    }
    return i===out.length?out.buffer:out.buffer.slice(0,i);
  }
  const resp=await fetch(path);
  if(!resp.ok)throw Error('缺少场景资源 '+path);
  return resp.arrayBuffer()
};
window.realmInflate=async bytes=>{
  if(!window.DecompressionStream)throw Error('请更新系统 WebView 或浏览器以载入扩展地图');
  const data=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Response(data).arrayBuffer()
};
window.kazeZones={
  gate:['城门市街','希干希纳 · 外门与运河','summer'],
  day:['墙内一日','希干希纳 · 老桥与市集','dusk'],
  wheat:['麦风里','希干希纳 · 麦田与风车','summer'],
  citadel:['风起环城','希干希纳 · 山城与村庄','summer'],
  castle:['浮游城','艾恩葛朗特 · 云上诸层','summer'],
  origin:['起始之镇','艾恩葛朗特 · 转移门广场','summer'],
  cabin:['湖畔木屋','艾恩葛朗特 · 杉林与船坞','dusk'],
  labyrinth:['迷宫区','艾恩葛朗特 · 青焰大厅','night'],
  ame:['青時雨','新宿御苑 · 2youg1','rain'],
  koenji:['高圆寺站 2026','中央线 · norio','dusk'],
  future:['高圆寺站 2126','百年之后 · norio','summer'],
  tide1:['骨拱入港','潮汐之上 · 海上钟楼','summer'],
  tide2:['龙脊长湾','潮汐之上 · 龙骨长堤','summer'],
  tide3:['花巷见帆','潮汐之上 · 紫藤石巷','summer'],
  tide4:['风过白阶','潮汐之上 · 白帆浅湾','summer'],
  tide5:['洞天龙吟','潮汐之上 · 翼龙与暗河','summer']
};
window.kazeZoneBuild=(id,k,s)=>id.startsWith('tide')?tideWorld(id,k,s):id==='ame'?ameWorld(k,s):['koenji','future'].includes(id)?stationWorld(id,k,s):['gate','day','wheat','citadel'].includes(id)?wallWorld(id,k,s):ainWorld(id,k,s);
