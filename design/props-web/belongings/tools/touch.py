from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu']); c=b.new_context(viewport=dict(width=852,height=393),device_scale_factor=2,has_touch=True,is_mobile=True); g=c.new_page(); ms=[]
    g.on('pageerror',lambda e:ms.append(str(e))); g.goto('file:///'+os.path.abspath(__import__('sys').argv[1]).replace('\\','/')); g.wait_for_function('window.__ready===true')
    g.evaluate("window.__d=[];(f=>f(f))(f=>requestAnimationFrame(t=>{__d.push(t);f(f)}))")
    k=393/1080; ox=(852-1920*k)/2; tap=lambda x,y:g.touchscreen.tap(ox+x*k,y*k)
    for n,(x,y),w in (('bag',(1010,530),1100),('tray',(960,540),1700),('wallet',(744,588),900),('open',(960,540),900),('photo',(648,576),1600),('lay',(1780,150),1000),('slip',(648,576),2400)):
        tap(x,y); g.wait_for_timeout(w); print(n,g.evaluate('__st()')); g.screenshot(path=f'{__import__("sys").argv[2]}/m_{n}.png')
    d=g.evaluate("__d.map((t,i)=>i?t-__d[i-1]:0)"); d=sorted(d); print('кадр, мс: середина',round(d[len(d)//2],1),'95%',round(d[int(len(d)*.95)],1),'макс',round(d[-1],1))
    q=g.context.new_cdp_session(g); P=lambda t,*a:q.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[dict(x=ox+x*k,y=y*k,id=i) for i,(x,y) in enumerate(a)]))
    h=lambda:g.evaluate('({...sel.h})'); P('touchStart',(960,540)); [P('touchMove',(960+i*20,540)) for i in range(10)]; P('touchEnd'); print('палец:',h()); P('touchStart',(860,540),(1060,540)); [P('touchMove',(860-i*20,540),(1060+i*20,540)) for i in range(10)]; P('touchEnd'); print('два пальца:',h())
    for i in range(6): g.locator('#back').tap(); g.wait_for_timeout(1500); print(g.evaluate('__st()')['mode'],end=' ')
    g.set_viewport_size(dict(width=393,height=852)); g.wait_for_timeout(200); print(g.evaluate("getComputedStyle(document.getElementById('rot')).display"),ms); b.close()
