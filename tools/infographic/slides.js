// node tools/infographic/slides.js <dir with 1.html..N.html> "<out prefix>" ["<full infographic .jpg>" "<all-in-one .pdf>"]
// Each slide → "<prefix> N.jpg" at 1080x1920. With the last two arguments, also one PDF: the full infographic page first, then every slide.
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const [, , dir, prefix, full, pdf] = process.argv;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 720, height: 1280}, deviceScaleFactor: 1.5});
  const files = fs.readdirSync(dir).filter(f => /^\d+\.html$/.test(f)).sort((a, c) => parseInt(a) - parseInt(c));
  const outs = [];
  for (const f of files) {
    await p.goto('file://' + path.resolve(dir, f), {waitUntil: 'networkidle'});
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
    const o = prefix + ' ' + parseInt(f) + '.jpg';
    await p.screenshot({path: o, type: 'jpeg', quality: 86});
    outs.push(o); console.log(o);
  }
  if (pdf) {  // images → PDF pages (each page the size of its picture), via a tiny HTML page printed by Chromium
    const imgs = [full, ...outs].map(f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64'));
    const sizes = [];
    for (const src of imgs) { sizes.push(await p.evaluate(s => new Promise(r => { const i = new Image(); i.onload = () => r([i.naturalWidth, i.naturalHeight]); i.src = s; }), src)); }
    const W = 720;  // css width of every page
    const pages = imgs.map((s, k) => `<section style="width:${W}px;height:${Math.round(W * sizes[k][1] / sizes[k][0])}px;page:p${k};break-after:page"><img src="${s}" style="width:100%;height:100%;display:block"></section>`).join('');
    const css = sizes.map((z, k) => `@page p${k}{size:${W}px ${Math.round(W * z[1] / z[0])}px;margin:0}`).join('');
    const title = path.basename(pdf, '.pdf');
    await p.setContent(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>${title}</title><style>${css}html,body{margin:0}</style></head><body>${pages}</body></html>`);
    await p.pdf({path: pdf, printBackground: true, preferCSSPageSize: true});
    console.log(pdf);
  }
  await b.close();
})();
