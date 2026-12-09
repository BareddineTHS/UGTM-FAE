const {chromium}=require('playwright');const [,,inp,out,pdf]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1.5});
await p.goto('file://'+inp,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.screenshot({path:out,fullPage:true});const h=await p.evaluate(()=>document.body.scrollHeight);console.log('h',h);
if(pdf){await p.addStyleTag({content:'@page{margin:0}'});await p.pdf({path:pdf,width:'1440px',height:(h+2)+'px',printBackground:true,pageRanges:'1'})}
await b.close()})();
