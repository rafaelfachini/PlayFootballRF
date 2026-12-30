// quadro final de cada card (build/mapa.json) -> build/stills/NN.png com transparência
const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
(async()=>{ const M=JSON.parse(fs.readFileSync('build/mapa.json')).cards, k=+process.argv[2], n=+process.argv[3];
 const b=await chromium.launch();
 for(let i=0;i<M.length;i++){ if(i%n!==k) continue; const c=M[i], o=`build/stills/${path.basename(c.f).split('.')[0]}.png`; if(fs.existsSync(o)) continue;
  const p=await b.newPage({viewport:{width:1920,height:1080}}); p.on('pageerror',e=>console.log('erro',i,c.type,e.message));
  await p.goto('file://'+path.resolve('mg/cards.html')+'#'+encodeURIComponent(JSON.stringify(c.p))); await p.waitForFunction('window.READY===true',null,{timeout:60000});
  const d=await p.evaluate('window.DURATION'); await p.evaluate(t=>window.renderFrame(t),Math.max(.1,d-.6));
  await (await p.$('canvas')).screenshot({path:o,omitBackground:!!c.ov}); await p.close(); }
 await b.close(); })();
