# Собрать страницу одним файлом: python build.py [<куда.html>]. esbuild и three 0.187 берутся из game/node_modules основной копии репозитория.
import os, sys, glob, base64, json, subprocess, tempfile
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M='E:/Projects/bunker-media/probes/doc_aging/books3d/'; N='E:/Projects/Detective-game-BUNKER/game/node_modules/.pnpm/'
js=tempfile.mktemp('.js'); ex=glob.glob(N+'@esbuild+win32-x64@0.28*/node_modules/@esbuild/win32-x64/esbuild.exe')[0]
subprocess.run([ex,D+'/books3d.js','--bundle','--minify','--format=iife','--global-name=B3','--alias:three='+N+'three@0.187.0/node_modules/three/build/three.module.js','--outfile='+js,'--log-level=warning'],check=True)
tex={os.path.basename(f)[:-5]:'data:image/webp;base64,'+base64.b64encode(open(f,'rb').read()).decode() for f in glob.glob(M+'tex/*.webp')}
h=open(D+'/books.html',encoding='utf8').read().replace('/*TEX*/','window.TEX='+json.dumps(tex)).replace('/*T3*/',open(js,encoding='utf8').read().replace('</script','<\\/script'))
o=sys.argv[1] if len(sys.argv)>1 else M+'books.html'; open(o,'w',encoding='utf8').write(h); print(o,round(os.path.getsize(o)/1e6,2),'МБ')
