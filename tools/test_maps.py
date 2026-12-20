"""Exercise travel, saved view locations and both spawns in each arena."""
from qa import *

with sync_playwright() as pw:
 b=boot(pw)
 errors=[]
 if '--desktop' in sys.argv:
  g=b.new_page(viewport={'width':846,'height':408},has_touch=True)
  g.goto((p/'风见町 · 电脑试玩.html').as_uri(),timeout=90000)
  g.wait_for_function('window.K?.ready',timeout=90000)
 else:g=load(b,'steps','&pixel=.83',846,408)
 g.on('pageerror',lambda e:errors.append(str(e)))
 zones=g.evaluate('Object.keys(K.cfg)')
 assert len(zones)==14
 count=0
 for i,zone in enumerate(zones):
  if i:clickmap(g,zone)
  assert g.evaluate('K.id')==zone
  n=g.evaluate('''()=>{K.frozen=true;
   K.spots.forEach((row,i)=>{
    K.api.go(i);
    if(![...K.pos.toArray(),K.pitch,K.yaw].every(Number.isFinite))throw Error(row[0])
   });
   K.api.go(0);K.api.step(.016);return K.spots.length
  }''')
  count+=n
  g.tap('#mode');g.tap('#solo')
  g.wait_for_function('K.duel.active')
  states=g.evaluate('''()=>{K.api.step(.03);return K.duel.players.map(({p})=>{
    let b=K.api.support(p.x,p.z,p.y);
    return [p.toArray().map(v=>+v.toFixed(2)),b.wall,b.ceiling-p.y<1.55]
  })}''')
  print(zone,n,states,flush=True)
  for pos,wall,low in states:
   if wall or low:errors.append((zone,pos,wall,low))
  g.tap('#mode');g.tap('#exitMatch')
  g.evaluate('K.frozen=false')
 print('Total locations',count)
 assert not errors,errors
 b.close()
server.shutdown()
