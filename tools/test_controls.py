"""Regression tests for remapping, touch editing and camera conventions."""
from qa import *

with sync_playwright() as pw:
 b=boot(pw)
 g=b.new_page(viewport={'width':800,'height':408},has_touch=True,device_scale_factor=1)
 g.set_default_timeout(9500)
 errors=[]
 g.on('pageerror',lambda e:errors.append(e.message))
 if '--desktop' in sys.argv:
  g.goto((p/'风见町 · 电脑试玩.html').as_uri())
 else:
  g.goto(url+'?pixel=1')
 g.wait_for_function('window.K?.ready',timeout=75000)
 tap=g.tap
 run=g.evaluate
 key=g.keyboard.press
 def box(id):return g.locator('#'+id).bounding_box()
 def center(id):
  r=box(id)
  return r['x']+r['width']/2,r['y']+r['height']/2
 def snap(name):g.screenshot(path='tools/controls-'+name+'.jpg',quality=94)
 def advance():
  g.wait_for_timeout(90)
  if errors:raise AssertionError(errors)
 def press_binding(action,code,slot=0):
  tap('[data-bind=%s][data-slot="%d"]'%(action,slot))
  key(code)
 def drag(x,y,X,Y):
  g.mouse.move(x,y);g.mouse.down();g.mouse.move(X,Y,steps=5);g.mouse.up()
 def look():
  prev=run('[K.yaw,K.pitch]')
  drag(394,219,441,181)
  after=run('[K.yaw,K.pitch]')
  return [a>b for a,b in zip(after,prev)]
 def touch_drag(id,x,y):
  start=center(id)
  c=g.context.new_cdp_session(g)
  for cmd,pts in [('touchStart',[start]),('touchMove',[(x,y)]),('touchEnd',[])]:
   c.send("Input.dispatchTouchEvent",{"type":cmd,"touchPoints":[dict(x=a,y=b,id=1) for a,b in pts]})
  c.detach();advance()
 advance()
 print('Boot',run('[K.id,K.pref.view,K.pref.speed]'))
 assert look()==[True,True]
 tap('#view')
 assert look()==[True,True]
 tap('#settings');tap('[data-tab=directions]');snap('axes')
 tap('[data-pref=invertX][data-val=true]');tap('#close')
 assert look()==[False,True]
 tap('#settings');tap('[data-tab=directions]');tap('#oldAxes');tap('#close')
 assert look()==[False,False]
 tap('#settings');tap('[data-tab=directions]');tap('#normalAxes')
 tap('[data-pref=invertY][data-val=true]');tap('[data-pref=stickX][data-val=true]');tap('[data-pref=stickY][data-val=true]');tap('[data-pref=flightPitch][data-val=false]')
 tap('#close')
 assert look()==[True,False]
 run("K.frozen=true;K.api.go(0);K.yaw=0;K.joy=[.61,-.69];for(let i=0;i<12;i++)K.api.move(1/60)")
 assert run("K.pos.x<-.85&&K.pos.z>1")
 run('K.joy=[0,0];K.api.go(0);K.frozen=false')
 print('Camera, independent axes and joystick inversion OK')
 key('p');tap('[data-tab=keys]');snap('keys')
 assert g.locator('.keyRow').count()==19
 tap('[data-bind=forward][data-slot="0"]')
 run("window.dispatchEvent(new KeyboardEvent('keydown',{code:'Unidentified',key:'k'}))")
 assert run("K.pref.bindings.forward[0]==='KeyK'")
 tap('#close')
 run("window.dispatchEvent(new KeyboardEvent('keydown',{key:'k'}))")
 assert run('K.keys.has("KeyW")')
 run("window.dispatchEvent(new KeyboardEvent('keyup',{code:'Unidentified',key:'K'}))")
 assert run('!K.keys.size')
 key('p');tap('[data-tab=keys]')
 press_binding('forward','i');press_binding('fly','x')
 press_binding('fire','2')
 assert g.locator('#bindPrompt').count()
 tap('#bindPrompt button:last-child')
 assert run("K.pref.bindings.fire[0]==='Digit2'&&K.pref.bindings.water[0]==='Digit1'")
 press_binding('view','z',1);press_binding('view','Escape')
 assert run("K.pref.bindings.view.join(',')==='KeyV,KeyZ'")
 tap('#close')
 g.keyboard.down('w');assert not run('K.keys.has("KeyW")');g.keyboard.up('w')
 g.keyboard.down('i');g.keyboard.down('ArrowUp');g.keyboard.up('i')
 assert run('K.keys.has("KeyW")');g.keyboard.up('ArrowUp');assert run('!K.keys.size')
 key('f');assert not run('K.flying')
 key('x');assert run('K.flying')
 key('z');assert run('K.pref.view===3')
 key('2');assert run('K.lastSpell.fire>0')
 print('Custom keyboard movement, alternate slots, swap, flight and spells OK')
 key('x');tap('#settings');tap('#editLayout');advance();snap('layout')
 assert run('K.menu==="layout"') and g.locator('#up').is_visible()
 x,y=center('water')
 touch_drag('fire',x,y)
 assert g.locator('#layoutSave').is_disabled()
 touch_drag('fire',421,291)
 assert g.locator('#layoutSave').is_enabled()
 g.locator('#layoutSize').fill('125')
 assert run('!K.lastSpell.dragon')
 snap('before-save')
 tap('#layoutSave');advance()
 assert run("K.menu==='' && !!K.pref.layout.fire")
 assert abs(center('fire')[0]-421)<3
 print('Moved a spell, current layout',run('K.pref.layout'))
 tap('#settings');tap('#editLayout');tap('#layoutReset');tap('#layoutCancel');tap('#close')
 assert abs(center('fire')[0]-421)<3
 g.reload();g.wait_for_function('window.K?.ready',timeout=75000);advance()
 assert abs(center('fire')[0]-421)<3 and run('K.pref.invertY && K.pref.bindings.forward[0]==="KeyI"&& !K.pref.flightPitch')
 assert abs(box('fire')['width']/box('storm')['width']-1.25)<.02
 tap('#fire');assert run('K.lastSpell.fire>0')
 tap('#settings');tap('#editLayout');tap('#layoutReset');tap('#layoutMirror');advance();snap('mirror')
 assert center('stick')[0]>600 and g.locator('#layoutSave').is_enabled()
 tap('#layoutSave');advance();tap('#fly');assert run('K.flying')
 assert center('up')[0]<170
 for w,h in [(684,320),(915,412),(1200,675)]:
  g.set_viewport_size({'width':w,'height':h});advance()
  for id in ('stick','pace','up','down','fire','water','storm','fly','dragon'):
   v=box(id)
   assert v['x']>=0 and v['y']>=0 and v['x']+v['width']<=w and v['y']+v['height']<=h,(id,v)
 print('Save, cancel, resize, mirror and reload OK')
 tap('#settings');tap('[data-tab=keys]');tap('#resetKeys');tap('#bindPrompt button:last-child')
 assert run("K.pref.bindings.forward[0]==='KeyW'&&K.pref.bindings.fire[0]==='Digit1'")
 tap('[data-tab=directions]');tap('#normalAxes');tap('#editLayout');tap('#layoutReset');tap('#layoutSave')
 assert run('!K.pref.invertY&&!Object.keys(K.pref.layout).length&&K.pref.flightPitch')
 if '--desktop' not in sys.argv:
  # Simulate the 1.0 WebView store and the new Android app store independently.
  run("localStorage.setItem('kaze.prefs',JSON.stringify({speed:4,view:1,quality:0}))")
  g.add_init_script("""window.KazePreferences={
   read:()=>sessionStorage.getItem('native'),
   write:data=>{sessionStorage.setItem('native',data);return true}
  }""")
  g.reload();g.wait_for_function('window.K?.ready',timeout=75000)
  assert run('K.pref.speed===4 && K.pref.view===1 && !K.pref.invertX')
  tap('#settings');tap('[data-tab=directions]');tap('#oldAxes')
  tap('[data-tab=keys]');press_binding('view','k',1)
  tap('#editLayout');tap('#layoutMirror');tap('#layoutSave')
  assert run("JSON.parse(sessionStorage.getItem('native')).layout.stick[0]>.5")
  run("localStorage.setItem('kaze.prefs',JSON.stringify({speed:1,view:3}))")
  g.reload();g.wait_for_function('window.K?.ready',timeout=75000);advance()
  assert run("K.pref.speed===4 && K.pref.invertX && K.pref.bindings.view[1]==='KeyK'")
  assert center('stick')[0]>600
  key('k');assert run('K.pref.view===3')
  print('Upgrade, preference precedence and cold page reload OK')
 assert not errors,errors
 print('All control checks passed')
 b.close()
server.shutdown()
