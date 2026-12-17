import os, sys, time, http.server, threading, functools, pathlib, json, base64
from playwright.sync_api import sync_playwright
p=pathlib.Path(__file__).resolve().parent.parent
os.chdir(p)
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(p/'game')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:%d/index.html'%server.server_port
def load(b,first='steps',params='',w=1100,h=610):
 g=b.new_page(viewport={'width':w,'height':h},has_touch=True,device_scale_factor=1)
 g.on('pageerror',lambda e:print('PAGE ERROR',e.stack[:1200],flush=True))
 g.on('console',lambda l:print(l.type,l.text[:1600],flush=True) if l.type in ['error','warning'] and '404' not in l.text and 'deprecated' not in l.text else None)
 g.goto(url+'?map='+first+params,wait_until='domcontentloaded',timeout=90000)
 g.wait_for_function('window.K?.ready',timeout=60000)
 g.wait_for_timeout(250)
 return g
def boot(pw):
 return pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--ignore-gpu-blocklist','--enable-gpu','--enable-webgl','--disable-background-timer-throttling','--force_high_performance_gpu','--no-first-run','--disable-extensions','--autoplay-policy=no-user-gesture-required'])
def report(g):
 print(g.evaluate('''()=>{const a=K.api,r=a.renderer;return [K.id,K.name,K.pos.toArray(),a.cam.position.toArray(),r.info.render,r.info.memory,r.info.programs.length,K.mapData.root.children.length,a.support(K.pos.x,K.pos.z,K.pos.y),a.hero.getObjectByName('UpperArmR')?.name]}'''),flush=True)
def capture(g,name,fmt='jpeg',code=''):
 raw=g.evaluate("()=>{"+code+";K.api.step(.012);return gameRenderer.domElement.toDataURL('image/"+fmt+"',.95).split(',')[1]}")
 pathlib.Path(name).write_bytes(base64.b64decode(raw))
def clickmap(g,id):
 g.evaluate('async id=>{await K.api.travel(id)}',id);g.wait_for_timeout(175)
if __name__=='__main__':
 with sync_playwright() as pw:
  b=boot(pw);args=sys.argv[1:] or ['steps','town','lake','city','coast','garden']
  g=load(b,args[0],'&pixel=1',1200,666)
  print('loaded',flush=True)
  g.screenshot(path='tools/ui.jpg',quality=88)
  for i,mapId in enumerate(args):
   if i:clickmap(g,mapId)
   report(g)
   capture(g,'tools/'+mapId+'.jpg')
   if not i:
    g.evaluate("K.api.cast('dragon')");g.wait_for_timeout(1450)
    capture(g,'tools/battle.jpg')
   for j in range(g.evaluate('K.spots.length')):
    bad=g.evaluate("""j=>{K.api.go(j);for(let i=0;i<4;i++)K.api.step(.03);const p=K.pos;return [K.name,K.api.support(p.x,p.z,p.y).wall,K.api.cam.position.distanceTo(p).toFixed(1),p.y.toFixed(2)]}""",j)
    print('spot',bad,flush=True)
  b.close()
 server.shutdown()
