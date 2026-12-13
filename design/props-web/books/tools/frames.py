# Кадры для проверки: python frames.py <папка> ; позы и ход раскрытия по кадрам
import os,sys
from playwright.sync_api import sync_playwright
U='file:///E:/Projects/bunker-media/probes/doc_aging/books3d/books.html'; O=sys.argv[1]; os.makedirs(O,exist_ok=True)
POS={'front':('{}',0),'q1':('{yaw:.75,pitch:.45}',0),'spine':('{yaw:1.25,pitch:.2}',0),'fore':('{yaw:-1.1,pitch:.35}',0),'back':('{yaw:Math.PI,pitch:0}',0),'backq':('{yaw:Math.PI-.6,pitch:-.4}',0),'bot':('{yaw:.3,pitch:-1.1}',0),'top':('{yaw:-.3,pitch:1.1}',0),'half':('{yaw:0,pitch:.5}',.5),'open':('{}',1),'openq':('{yaw:.4,pitch:.6}',1),'openb':('{yaw:Math.PI-.3,pitch:.3}',1)}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu']); g=b.new_page(viewport=dict(width=900,height=900)); ms=[]; g.on('pageerror',lambda e:ms.append(str(e))); g.on('console',lambda m:ms.append(m.text) if m.type in('error','warning') else None)
    g.goto(U+'#clean'); g.wait_for_function('window.__ready===true',timeout=60000)
    for i in ('kate','mika'):
        for n,(h,k) in POS.items(): g.evaluate(f"__set('{i}',{h},{k})"); g.screenshot(path=f'{O}/{i}_{n}.png')
    print(g.evaluate('__st()'),ms[:6]); b.close()
