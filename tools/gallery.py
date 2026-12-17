from qa import *
(p/'game'/'places').mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=boot(pw)
 g=load(b,'steps','&pixel=1&first&clean',1024,1024)
 g.evaluate('K.frozen=true')
 capture(g,'icon.png','png',"K.pos.x=-.35;K.pos.z=.42;K.pitch=-.237;K.yaw=.022;K.api.cam.fov=73;K.api.cam.updateProjectionMatrix()")
 g.set_viewport_size({"width":864,"height":472})
 for id,code in [('steps',"K.pos.z=-.23;K.pos.x=-.61;K.pitch=-.198;K.yaw=.042;"),('town','K.pitch=.087;K.pos.x=-2.7;K.yaw=.216;'),('city','K.pitch=.081;K.pos.z=1.37;K.yaw=.22;'),('coast','K.t=3.22;K.pitch=-.095;'),('lake','K.pos.z+=4.72;K.pitch=-.046;'),('garden','K.pitch=-.049;')]:
  clickmap(g,id)
  capture(g,'game/places/'+id+'.jpg','jpeg',code)
  print(id)
 g.evaluate('K.frozen=false;document.querySelector("#atlas").click()')
 g.wait_for_timeout(395)
 g.screenshot(path='tools/menu.jpg',quality=94)
 b.close()
server.shutdown()
