"""Headless WebGL and two independent client simulations with a deterministic bridge.
Run test_room.py separately to exercise the real JVM socket transport.
"""
from qa import *

errors=[]
def page(b,zone):
    g=b.new_page(viewport={'width':856,'height':408},has_touch=True)
    g.set_default_timeout(20000)
    g.on('pageerror',lambda e:errors.append(e.stack))
    g.on('console',lambda m:errors.append(m.text[:420]) if m.type=='error' and '404' not in m.text else None)
    g.add_init_script("""window.outbox=[];window.KazeLAN={send(v){outbox.push(v);return true},
        host(){window.channel='host'},join(){window.channel='client'},close(){window.channel=null}};
        window.inbox=detail=>dispatchEvent(new CustomEvent('kaze:lan',{detail}));
        window.advance=(n)=>{for(let i=0;i<n;i++){K.t+=.05;K.duel.tick(.05);K.spells.tick(.05);K.api.magic.update(.05)}}
        """)
    g.goto(url+'?pixel=1&map='+zone,wait_until='domcontentloaded')
    g.wait_for_function('window.K?.ready',timeout=80000)
    g.evaluate('K.frozen=true')
    return g

def relay(src,dst):
    arr=src.evaluate('outbox.splice(0)')
    if arr:dst.evaluate("arr=>arr.forEach(data=>inbox({type:'message',data}))",arr)
def frames(h,c,n):
    for j in range(n):
        for a,b in [(h,c),(c,h)]:
            a.evaluate('advance(2)')
            relay(a,b)

with sync_playwright() as pw:
    b=boot(pw)
    h=page(b,'origin')
    h.tap('#book');h.tap('[data-slot="2"]');h.tap('[data-equip="meteor"]')
    assert h.evaluate("K.pref.book[0][2]==='meteor'")
    h.tap('#bookReset');h.tap('#close');h.tap('#mode');h.tap('#solo')
    h.wait_for_function('K.duel.active')
    h.evaluate('advance(63);K.api.step(.012)')
    h.tap('#deck');h.tap('#fire')
    h.evaluate('advance(12);K.api.step(.012)')
    h.screenshot(path='tools/battle.jpg')
    h.evaluate('advance(12)')
    assert h.evaluate('K.duel.players[1].hp===64')
    h.evaluate('advance(2800)')
    assert h.evaluate('K.menu==="mode" && K.duel.locked')
    h.tap('#again');assert h.evaluate('K.duel.players.every(x=>x.hp===100)')
    h.tap('#mode');h.tap('#exitMatch')
    assert h.evaluate('!K.duel.active')
    print('OK custom loadout, tsunami, bot, result and restart')
    h.tap('#water')
    h.evaluate('advance(40)')
    clickmap(h,'labyrinth')
    h.tap('#water')
    h.wait_for_function("K.ready && K.id==='origin'")
    assert h.evaluate("K.pos.distanceTo(new THREE.Vector3(-9,.04,24))<.2")
    print('OK cross-map portal')
    c=page(b,'cabin')
    h.tap('#mode');h.tap('#hostRoom')
    c.tap('#mode');c.fill('#hostIp','192.168.1.2');c.fill('#pairCode','123456');c.tap('#joinRoom')
    for g,role in [(h,'host'),(c,'client')]:
        g.wait_for_function('window.channel')
        g.evaluate("role=>inbox({type:'connected',role})",role)
    relay(h,c)
    c.wait_for_function("K.id==='origin' && K.ready && outbox.length")
    relay(c,h);relay(h,c)
    frames(h,c,34)
    for g in (h,c):assert g.evaluate('K.duel.active&&!K.duel.locked')
    c.tap('#fire');frames(h,c,9)
    for g in (h,c):assert g.evaluate('K.duel.players[0].hp===83')
    h.tap('#storm');frames(h,c,7)
    for g in (h,c):assert g.evaluate('K.duel.players[1].away>0')
    assert c.evaluate('K.pos.distanceTo(K.duel.players[0].p)>8')
    new_position=c.evaluate('K.pos.toArray()')
    frames(h,c,54)
    assert c.evaluate('K.pos.toArray()')==new_position
    assert c.evaluate('K.duel.players[1].away===0 && !K.duel.locked')
    c.tap('#deck');c.tap('#deck');c.tap('#dragon');frames(h,c,7)
    assert h.evaluate('K.duel.players[1].hp===100')
    c.tap('#fire');frames(h,c,5)
    h.tap('#fire');frames(h,c,15)
    assert h.evaluate('K.duel.players[1].hp===100')
    h.tap('#mode');h.tap('#again');relay(h,c)
    assert c.evaluate('K.duel.players.every(x=>x.hp===100)&&K.duel.locked')
    frames(h,c,34)
    c.tap('#storm');frames(h,c,4)
    assert h.evaluate('!!K.riders.pilots[1]') and c.evaluate('K.riders.driving')
    frames(h,c,11)
    for g in (h,c):assert g.evaluate('K.duel.players[0].hp<100 && !K.riders.pilots[1]')
    c.tap('#water');frames(h,c,6)
    for g in (h,c):assert g.evaluate('!!K.riders.riders[1]')
    c.tap('#engage');frames(h,c,3)
    for g in (h,c):assert g.evaluate('!K.riders.riders[1]')
    print('OK guest controlled dragon impact, mount and dismount')
    for g in (h,c):
        g.evaluate("inbox({type:'closed',reason:'test'})")
        assert g.evaluate('!K.duel.online&&!K.duel.active')
    print('OK map sync, countdown, damage, projectile exile, heal, shield, rematch, disconnect')
    b.close()
    assert not errors,errors
server.shutdown()
