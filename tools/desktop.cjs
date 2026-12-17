const fs=require('fs'),p=require('path');process.chdir(p.join(__dirname,'../game'));
const read=name=>fs.readFileSync(name,'utf8'),data=(file,mime='image/jpeg')=>'data:'+mime+';base64,'+fs.readFileSync(file).toString('base64');
let pics={};for(let key of fs.readdirSync('places'))pics[key.slice(0,-4)]=data('places/'+key);
const assets={pics,sky:data('cloud.jpg'),models:Object.fromEntries(['Toon','LOD1'].map(name=>[name,data('A77_'+name+'.glb','application/octet-stream')]))};
let page=read('index.html').replace('<link rel="stylesheet" href="style.css">',()=>'<style>'+read('style.css')+'</style><link rel="icon" href="'+pics.steps+'">');
page=page.replace('<script src="plates.js">',()=>'<script>window.localAssets='+JSON.stringify(assets)+'</script><script src="plates.js">');
page=page.replace(/<script src="(.*?.js)"><\/script>/g,(_,file)=>{
 let src=read(file);
 if(file==='play.js')src=src.replace("'A77_'+name+'.glb'",'localAssets.models[name]');
 if(file==='sky.js')src=src.replace("'cloud.jpg'",'localAssets.sky');
 if(file==='ui.js')src=src.replace("url(places/'+id+'.jpg)","url('+localAssets.pics[id]+')");
 return '<script>\n'+src.replace(/<\/script/ig,'<\\/script')+'\n</script>\n'
});
for(const file of ['../LICENSE','../NOTICE.md','THREE-LICENSE.txt']){
 const notice=read(file);
 if(/<!--|--!?>/.test(notice))throw new Error('Invalid HTML comment in '+file);
 page+='\n<!--\n'+p.basename(file)+'\n'+notice+'\n-->';
}
fs.writeFileSync('../风见町 · 电脑试玩.html',page);
console.log('Complete',page.length,'characters')
