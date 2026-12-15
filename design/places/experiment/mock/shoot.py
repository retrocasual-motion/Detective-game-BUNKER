"""Снимки макетов OP через Playwright. Сервер: python -m http.server 8766 --directory design/places/experiment
Запуск: python shoot.py op_a op_b ...  → E:/Projects/bunker-media/places/experiment/op/<имя>.png"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__import__("os").environ.get("SHOOT_OUT", "E:/Projects/bunker-media/places/experiment/op"))
OUT.mkdir(parents=True, exist_ok=True)
names = sys.argv[1:] or ["op_a", "op_b", "op_c", "op_d"]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.on("console", lambda m: print("console:", m.text))
    pg.on("pageerror", lambda e: print("ERR:", e))
    for n in names:
        pg.goto(f"http://127.0.0.1:8766/mock/{n}" if "?" in n else f"http://127.0.0.1:8766/mock/{n}.html")
        pg.wait_for_function("window.__ready === true", timeout=15000)
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / (n.replace(".html", "").replace("?v=", "_").replace("?", "_").replace("&", "_").replace("=", "") + ".png")))
        lab = pg.evaluate("window.__labels || null")
        if lab: print([(l[0][:10], l[1], l[2]) for l in lab if l[2] != "in"])
        print("shot", n)
    b.close()
