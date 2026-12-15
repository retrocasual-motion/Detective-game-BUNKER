# Докопировать на D: всё, что изменилось на C: с прошлого раза. C: только читается, на D: ничего не удаляется.
# С ключом --test только показывает, что изменилось.
import os,sys,shutil,stat,json,time
sys.stdout.reconfigure(encoding='utf-8')
TEST='--test' in sys.argv
R=r'D:\Перенос системы'; D=R+r'\Копия C'; K=R+r'\Ключи и лицензии'
U=r'C:\Users\USER'; A=U+r'\AppData\Roaming'; LO=U+r'\AppData\Local'; PF=r'C:\Program Files'
B=r'C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support'; CD=LO+r'\Claude-Data\claude_pzs8sxrjxfjjc'
L=lambda p:'\\\\?\\'+p
BIG=('vm_bundles','Cache','claude-code','claude-code-vm','Code Cache','GPUCache','GrShaderCache','ShaderCache','DawnWebGPUCache','DawnGraphiteCache','Shared Dictionary','Network')
# (папка, что пропустить на верхнем уровне, фильтр имён для файлов верхнего уровня или None = всё дерево)
jobs=[(U+'\\'+d,(),None) for d in ('Desktop','Videos','Saved Games','YandexDisk','Pictures','Music','c4d-skills','.gemini','.copilot','.claude','.codex','.vscode','.vscode-shared','.plasticity','.pixelsorterstudio','blenderkit_data','Documents')]
jobs+=[(U+r'\Downloads',('DaVinci Resolve Studio 21.0.1','DaVinci Resolve Studio 21.2.0.6'),None),(U,(),('.claude.json','.claude.json.backup','.claude.json.bak-c4d','.gitconfig'))]
jobs+=[(A+'\\'+d,(),None) for d in ('Blackmagic Design','Claude',r'Code\User','Adobe','Blender Foundation','Plasticity','aescripts','BattleAxe','Film Impact','Knights of the Editing Table','Wraith','Pixel Sorter Studio','PhantomEditor','SpellBook','AuphonicResolve','Ola script UI','(BOUNCr_1-1_assets)','Towards Inner Momentum','Maxon','io.github.clash-verge-rev.clash-verge-rev','Hiddify','KeyRay','SoundSwitch','G HUB','LGHUB','logioptionsplus','TgWsProxy','HandBrake','Stacher7','obsidian',r'Microsoft\Windows\Start Menu\Programs\Startup')]
jobs+=[(LO+'\\'+d,(),None) for d in ('LGHUB','LogiOptionsPlus','AmneziaVPN.ORG','Happ')]+[(CD,BIG,None),(B+r'\LUT',(),None),(r'C:\ProgramData\Maxon',(),None)]
for v in ('2026','2027'):
    ae=PF+rf'\Adobe\Adobe After Effects {v}\Support Files'
    jobs+=[(ae+r'\Plug-ins\VideoCopilot',(),None),(ae+r'\Scripts\ScriptUI Panels',(),None),(ae+r'\Plug-ins',(),('*.aex','IrisBlurSDK.dll')),(PF+rf'\Maxon Cinema 4D {v}\plugins',('Redshift',),None)]
jobs+=[(PF+r'\Adobe\Common\Plug-ins\7.0\MediaCore',(),None),(r'C:\Program Files (x86)\Common Files\Adobe\CEP\extensions',(),None)]
import fnmatch
def walk(root,skip,names):
    st=[(root,True)]
    while st:
        d,top=st.pop()
        try: it=list(os.scandir(L(d)))
        except OSError as e: bad.append((d,'папка: '+str(e.strerror))); continue
        for e in it:
            s=e.stat(follow_symlinks=False); p=d+'\\'+e.name
            if stat.S_ISDIR(s.st_mode):
                if names or s.st_file_attributes&0x400 or (top and e.name in skip): continue
                st.append((p,False))
            elif not names or any(fnmatch.fnmatch(e.name.lower(),n.lower()) for n in names): yield p,s
bad=[]; n=c=0; size=0; changed=[]
try: known={b[0].lower() for b in json.load(open(R+r'\Журналы\Проверка-1.json',encoding='utf-8'))['bad']}
except OSError: known=set()
for root,skip,names in jobs:
    if not os.path.isdir(L(root)): print('   нет папки:',root); continue
    for p,s in walk(root,skip,names):
        n+=1; t=D+p[2:]
        try: o=os.stat(L(t))
        except OSError: o=None
        if o and o.st_size==s.st_size and abs(o.st_mtime-s.st_mtime)<=2: continue
        if not o and p.lower() in known: continue   # диск не отдал этот файл ещё в первый раз
        changed.append(p); size+=s.st_size
        if TEST: continue
        tmp=t+'.tmp_copy'
        try:
            os.makedirs(L(os.path.dirname(t)),exist_ok=True); shutil.copy2(L(p),L(tmp)); os.replace(L(tmp),L(t)); c+=1
        except OSError as e:
            try: os.remove(L(tmp))
            except OSError: pass
            if not os.path.exists(L(p)): continue   # временный файл успел исчезнуть
            bad.append((p,('занят программой' if getattr(e,'winerror',0) in (32,33) else str(e.strerror))))
if not TEST:
    for a,b in ((U+r'\.ssh',K+r'\ssh'),(B+r'\.license',K+r'\Resolve\.license'),(B+r'\License',K+r'\Resolve\License')):
        if os.path.isdir(a): shutil.copytree(a,b,dirs_exist_ok=True)
print(f'   проверено файлов: {n}; новых и изменённых: {len(changed)} ({size/2**20:.0f} МБ); скопировано: {c}')
if TEST:
    for p in changed[:15]: print('     ',p)
for p,w in bad[:40]: print('   НЕ СКОПИРОВАН:',p,'-',w)
with open(R+r'\Журналы\Обновление-копии.txt','a',encoding='utf-8') as f:
    f.write(time.strftime('%d.%m.%Y %H:%M')+(' (проверка)' if TEST else '')+f' файлов {n}, изменилось {len(changed)}, скопировано {c}, ошибок {len(bad)}\n'+''.join(f'  {p} - {w}\n' for p,w in bad))
sys.exit(1 if bad else 0)
