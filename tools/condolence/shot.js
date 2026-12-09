// usage: node tools/condolence/shot.js /tmp/out.html "/tmp/<file>.jpg" ["/tmp/<file>.pdf"]
const {chromium}=require('playwright');const [,,inp,out,pdf]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+inp,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const over=await p.evaluate(()=>{const i=document.querySelector('.in');return i.lastElementChild.getBoundingClientRect().bottom>i.getBoundingClientRect().bottom+2});
if(over)console.error('WARNING: text is too long for the card, shorten it');
await p.screenshot({path:out,type:'jpeg',quality:90});
if(pdf){await p.addStyleTag({content:'@page{margin:0}'});await p.pdf({path:pdf,width:'1080px',height:'1350px',printBackground:true,pageRanges:'1'})}
await b.close()})();
