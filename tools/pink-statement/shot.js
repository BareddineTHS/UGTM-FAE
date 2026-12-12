const {chromium}=require('playwright');const [,,inp,out,pdf]=process.argv;
// Long format: 1440px wide, height = content. Phone format (spec "format":"phone"): exactly 1080x1920 CSS (9:16), shot at 1.5x.
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1.5});
await p.goto('file://'+require('path').resolve(inp),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const w=await p.evaluate(()=>document.body.offsetWidth);
if(w<1440){await p.setViewportSize({width:w,height:1920});await p.waitForTimeout(500);const fit=await p.evaluate(()=>document.body.dataset.fit);if(fit==='long')console.log('WARNING: text too long for one phone screen; use the normal format or shorten it');}
await p.screenshot({path:out,fullPage:true});const h=await p.evaluate(()=>document.body.scrollHeight);console.log('w',w,'h',h);
if(pdf){await p.addStyleTag({content:'@page{margin:0}'});await p.pdf({path:pdf,width:w+'px',height:(h+2)+'px',printBackground:true,pageRanges:'1'})}
await b.close()})();
