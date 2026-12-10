// usage: node tools/opinion/pdf.js /tmp/a.html "docs/رأي - <title> - <author>.pdf"   (A4, see pdf.py)
const {chromium}=require('playwright');const [,,inp,out]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+inp,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const h=await p.evaluate(()=>document.querySelector('.pg').scrollHeight);if(h>1125)console.error('NOTE: '+h+'px, runs onto a 2nd page');
await p.pdf({path:out,format:'A4',printBackground:true,margin:{top:0,bottom:0,left:0,right:0}});await b.close()})();
