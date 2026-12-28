"""Run from the checkout with Playwright + Chrome. Pass --desktop for the offline file."""
from qa import *

with sync_playwright() as pw:
    b=boot(pw)
    g=b.new_page(viewport={'width':916,'height':486},has_touch=True)
    errors=[]
    g.on('pageerror',lambda e: errors.append(e.message))
    g.on('console',lambda line:errors.append(line.text[:720]) if line.type=='error' and '404' not in line.text else None)
    g.goto((p/'风见町 · 电脑试玩.html').as_uri() if '--desktop' in sys.argv else url+'?pixel=.9',timeout=120000)
    g.wait_for_function("window.K?.ready",timeout=90000)
    assert g.is_hidden('#tour')
    g.tap('#atlas')
    g.tap('[data-start="17"]')
    assert g.locator('.card:visible').count()==5
    g.tap('.confirm')
    g.wait_for_function("K.id==='tide1'&&K.ready",timeout=60000)
    for i in range(1,6):
        key='tide'+str(i)
        if i>1: clickmap(g,key)
        assert g.evaluate('K.id')==key
        assert g.evaluate('K.spots.length')==8
        assert g.is_visible('#tour')
        assert '小梦' not in g.inner_text('body')
        g.wait_for_function("K.area.music.readyState>=2")
        assert abs(g.evaluate("K.area.music.duration")-60)<.09
        stats=g.evaluate("""()=>{
          const a=K.api;K.frozen=true;
          let walking=0;
          for(let j=0;j<K.spots.length;j++){
            a.go(j);a.step(.01);
            const {x,y,z}=K.pos,b=a.support(x,z,y);
            if(b.wall||y<b.floor-.04||b.ceiling-y<1.54)throw Error(K.name);
            if(!K.flying)walking++;
          }
          a.go(0);a.step(.02);K.frozen=false;
          return {walking,triangles:gameRenderer.info.render.triangles}
        }""")
        print(key,stats,flush=True)
        if i in [3,4]: assert stats['walking']>=2
        g.tap('#tour')
        g.wait_for_function("K.touring && K.area.music.currentTime>.12")
        assert g.is_hidden('#hud') and g.is_visible('#flightExit')
        assert g.inner_text('#flightView').strip()==g.inner_text('#flightExit').strip()
        assert '小梦' not in g.inner_text('body')
        g.keyboard.press("KeyF")
        g.evaluate("dispatchEvent(new Event('kaze:pause'))")
        assert g.evaluate("K.area.music.paused")
        parked=g.evaluate('K.api.cam.position.toArray()')
        g.wait_for_timeout(140)
        assert g.evaluate('K.api.cam.position.toArray()')==parked
        g.evaluate("dispatchEvent(new Event('kaze:resume'))")
        g.wait_for_function("!K.area.music.paused")
        g.wait_for_timeout(160)
        assert g.evaluate('K.api.cam.position.toArray()')!=parked
        if i%2:g.keyboard.press('Escape')
        else:g.tap('#flightExit')
        assert g.evaluate("!K.touring && K.area.music.paused && !K.hide")
        g.evaluate("""()=>{
          K.pref.volume=false;K.api.tour();
          const now=performance.now.bind(performance),duration=60;
          try{
            for(const t of [0,7,14,22,29,42,51,59.92,duration]){
              const simulated=now()+t*1000;
              performance.now=()=>simulated;
              K.api.step(.012);
              if(!K.area.music.paused||!K.api.cam.position.toArray().every(Number.isFinite))throw Error('camera/audio');
              if(t<59&& !K.touring)throw Error('early end')
            }
          }finally{performance.now=now;K.pref.volume=true}
        }""")
        assert g.evaluate("!K.touring && !K.hide && K.area.music.paused")
        for sky in ('night','dusk','rain','summer'):
            g.evaluate("name=>{K.api.setWeather(name);K.api.step(.012)}",sky)
        if i==2:g.set_viewport_size({'width':409,'height':860})
    clickmap(g,'steps')
    assert g.evaluate("K.id==='steps' && !K.touring && K.api.cam.far<1500")
    assert g.is_hidden('#tour')
    assert not errors,errors
    b.close()
server.shutdown()
