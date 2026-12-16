"""Крупные вырезки нижней полосы (шкала времени) из tl.html: 2× по пикселям.
Запуск (сервер 8766 из design/places/experiment): python shoot_tl.py "tl.html?v=1&r=1" ... → SHOOT_OUT/<имя>.png"""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(os.environ.get("SHOOT_OUT", "E:/Projects/bunker-media/places/experiment/ui"))
OUT.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=2)
    pg.on("pageerror", lambda e: print("ERR:", e))
    for n in sys.argv[1:]:
        pg.goto(f"http://127.0.0.1:8766/mock/{n}")
        pg.wait_for_function("window.__ready === true", timeout=15000)
        pg.wait_for_timeout(300)
        name = n.replace(".html", "").replace("?", "_").replace("&", "_").replace("=", "")
        pg.screenshot(path=str(OUT / f"{name}.png"), clip={"x": 12, "y": 696, "width": 1576, "height": 196})
        print("shot", name)
    b.close()
