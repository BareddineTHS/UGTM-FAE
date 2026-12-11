const {JSDOM}=require('jsdom');const fs=require('fs');
const oldH=fs.readFileSync(process.argv[2],'utf8'),newH=fs.readFileSync(process.argv[3],'utf8');
const sels=h=>{const d=new JSDOM(h).window.document;const out=new Set();
 for(const st of d.querySelectorAll('style')){const sh=st.sheet;if(!sh)continue;
  const walk=rs=>{for(const r of rs){if(r.selectorText)out.add(r.selectorText);if(r.cssRules)walk(r.cssRules)}};walk(sh.cssRules)}return out};
const o=sels(oldH),n=sels(newH);const added=[...n].filter(s=>!o.has(s));
const od=new JSDOM(oldH).window.document;let bad=0;
for(const s of added){let m=[];try{m=[...od.querySelectorAll(s.replace(/::?[a-z-]+(\([^)]*\))?/g,''))]}catch(e){continue}
 if(m.length){bad++;console.log('NEW RULE HITS OLD ELEMENTS:',s,'->',m.slice(0,3).map(e=>e.outerHTML.slice(0,90)).join(' | '))}}
console.log('added selectors',added.length,'hitting old elements',bad);
