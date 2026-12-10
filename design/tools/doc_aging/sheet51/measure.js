const path=require('path'); const {pathToFileURL}=require('url');
const {chromium}=require(process.env.PW);
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:794,height:1123}});
 await p.goto(pathToFileURL(path.resolve(process.argv[2])).href+'#layer=all'); await p.waitForTimeout(1500);
 const r=await p.evaluate(()=>{
  const MM=3.7795, out={overflow:window.__overflow,lines:[],words:[]};
  const col=document.getElementById('col');
  const tw=document.createTreeWalker(col,NodeFilter.SHOW_TEXT); let n;
  while(n=tw.nextNode()){ const re=/\S+/g; let m; while(m=re.exec(n.data)){ const rg=document.createRange(); rg.setStart(n,m.index); rg.setEnd(n,m.index+m[0].length);
    const rc=rg.getClientRects()[0]; out.words.push({w:m[0],x:+(rc.left/MM).toFixed(2),y:+(rc.top/MM).toFixed(2),r:+(rc.right/MM).toFixed(2),b:+(rc.bottom/MM).toFixed(2)}); } }
  for(const id of ['sigL','sigR','hNick','hPsych','hPsychTop']){const e=document.getElementById(id).getBoundingClientRect(); out[id]=[e.left/MM,e.top/MM,e.right/MM,e.bottom/MM].map(v=>+v.toFixed(1));}
  out.colBottom=+(col.getBoundingClientRect().bottom/MM).toFixed(1); return out;});
 console.log(JSON.stringify(r)); await b.close();})();
