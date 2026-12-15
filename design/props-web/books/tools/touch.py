# Проверка: вплотную на границе 0,16 мм/точку, ход раскрытия по кадрам, мышь и касания. python touch.py <папка>
import os,sys
from playwright.sync_api import sync_playwright
U='file:///E:/Projects/bunker-media/probes/doc_aging/books3d/books.html'; O=sys.argv[1]; os.makedirs(O,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu']); g=b.new_page(viewport=dict(width=1366,height=768)); ms=[]; g.on('pageerror',lambda e:ms.append(str(e))); g.goto(U); g.wait_for_function('window.__ready===true',timeout=60000)
    st=lambda:g.evaluate('__st()'); g.screenshot(path=f'{O}/d0.png')
    cx,cy=683,330; g.mouse.move(cx,cy); g.mouse.down(); g.mouse.move(cx+150,cy+40,steps=8); g.mouse.up(); g.wait_for_timeout(100); a=st(); print('поворот',a['yaw'],a['pitch']); g.mouse.click(cx,cy,button='right'); g.wait_for_timeout(500); print('сброс',st()['yaw'],st()['pitch'])
    g.mouse.move(cx+60,cy+60); [g.mouse.wheel(0,-400) for _ in range(6)]; g.wait_for_timeout(100); a=st(); print('предел',a['z'],a['zm']); g.mouse.down(button='middle'); g.mouse.move(cx-60,cy-40,steps=5); g.mouse.up(button='middle'); print('сдвиг',st()['x']-a['x'],st()['y']-a['y']); g.mouse.click(cx,cy,button='right'); g.wait_for_timeout(500)
    g.evaluate("window.__d=[];(f=>f(f))(f=>requestAnimationFrame(t=>{__d.push(t);f(f)}))"); g.mouse.click(cx,cy); g.wait_for_timeout(1100); a=st(); print('открыта',a['k'],a['busy']); g.screenshot(path=f'{O}/d1.png')
    d=sorted(g.evaluate("__d.map((t,i)=>i?t-__d[i-1]:0)")); print('кадр мс: середина',round(d[len(d)//2],1),'95%',round(d[int(len(d)*.95)],1),'макс',round(d[-1],1))
    g.mouse.click(683,340); g.wait_for_timeout(1100); print('закрыта',st()['k']); g.click('#bB'); g.wait_for_timeout(900); print('оборот',st()['yaw'],g.inner_text('#bB')); g.click('#bM'); g.click('#bL'); g.wait_for_timeout(200); g.screenshot(path=f'{O}/d2.png')
    g.evaluate("__set('mika',{},0);__toggle();0")
    for i in range(9): g.evaluate('__t(102)'); g.screenshot(path=f'{O}/o{i}.png',clip=dict(x=283,y=0,width=800,height=700))
    print(ms); c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2.5,has_touch=True,is_mobile=True); g=c.new_page(); g.on('pageerror',lambda e:ms.append(str(e))); g.goto(U); g.wait_for_function('window.__ready===true',timeout=60000); g.screenshot(path=f'{O}/m0.png')
    q=c.new_cdp_session(g); P=lambda t,*a:q.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[dict(x=x,y=y,id=i) for i,(x,y) in enumerate(a)]))
    P('touchStart',(200,380)); [P('touchMove',(200+i*12,380)) for i in range(10)]; P('touchEnd'); print('палец',g.evaluate('__st()')['yaw']); P('touchStart',(150,380),(250,380)); [P('touchMove',(150-i*8,380),(250+i*8,380)) for i in range(12)]; P('touchEnd'); print('щипок',g.evaluate('__st()')['z'])
    g.evaluate("__set('mika',{},0);man=false;0"); g.touchscreen.tap(196,380); g.wait_for_timeout(1100); print('касание открыло',g.evaluate('__st()')['k']); g.screenshot(path=f'{O}/m1.png')
    c=b.new_context(viewport=dict(width=1000,height=700),device_scale_factor=2); g=c.new_page(); g.goto(U+'#clean'); g.wait_for_function('window.__ready===true',timeout=60000)
    for n,(i,h,k) in dict(name=('kate','{yaw:Math.PI,z:9,x:0,y:60}',0),spine=('kate','{yaw:1.15,pitch:.1,z:9,y:0}',0),corner=('kate','{yaw:-.5,pitch:.5,z:9,x:-330,y:400}',0),moon=('mika','{yaw:.2,pitch:.2,z:9,y:380}',0),gutter=('mika','{pitch:.3,z:9,y:300}',1),edge=('mika','{yaw:-.9,pitch:.9,z:9,x:-100,y:200}',0)).items():
        g.evaluate(f"__set('{i}',{h},{k});cur.h.z=Math.min(cur.h.z,zmax(cur));draw()"); g.screenshot(path=f'{O}/z_{n}.png')
    print(ms); b.close()
