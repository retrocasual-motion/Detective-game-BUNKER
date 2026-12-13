import http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='.'); H.log_message=lambda *a:None
s=http.server.ThreadingHTTPServer(('127.0.0.1',8791),H); threading.Thread(target=s.serve_forever,daemon=True).start()
C=[('53 вещи, сырые: 150 тыс. тр., карты 2048',53,150000,2048,True,True),('53 вещи, сжатые: 8 тыс., 1024',53,8000,1024,True,True),('5 вещей пакета живьём: 8 тыс., 1024',5,8000,1024,True,True),('одна вещь в руках, лоток — картинка',1,8000,1024,True,False)]
with sync_playwright() as p:
    for nm,a in (('RTX',['--use-angle=d3d11','--enable-gpu']),('процессор',['--use-angle=swiftshader','--enable-unsafe-swiftshader'])):
        b=p.chromium.launch(args=a); g=b.new_page(viewport=dict(width=1366,height=768)); g.on('pageerror',lambda e:print('ERR',e)); g.goto('http://127.0.0.1:8791/t.html'); g.wait_for_function('window.ok===1',timeout=60000)
        print(nm,g.evaluate("(()=>{const x=document.createElement('canvas').getContext('webgl2');const e=x.getExtension('WEBGL_debug_renderer_info');return x.getParameter(e.UNMASKED_RENDERER_WEBGL)})()"))
        for n,*v in C:
            if nm=='процессор': b_=1
            print('  ',n,g.evaluate('a=>run(...a)',v),flush=True)
        b.close()
s.shutdown()
