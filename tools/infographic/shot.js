// node tools/infographic/shot.js in.html out.jpg [out.pdf]  (also used by tools/news-image/)
// JPG at 2x (crisp on phones), PDF = one page, real text, same size as the layout.
const {chromium} = require('playwright');
const [, , inp, out, pdf] = process.argv;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1200, height: 400}, deviceScaleFactor: 2});
  await p.goto('file://' + require('path').resolve(inp), {waitUntil: 'networkidle'});
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  const w = await p.evaluate(() => document.documentElement.scrollWidth);
  const h = await p.evaluate(() => Math.max(document.documentElement.scrollHeight, Math.ceil(document.body.getBoundingClientRect().height)));
  await p.setViewportSize({width: w, height: h});
  await p.screenshot({path: out, type: 'jpeg', quality: 88, fullPage: true});
  console.log('size', w, h);
  if (pdf) {
    await p.addStyleTag({content: '@page{margin:0;size:' + w + 'px ' + h + 'px}'});
    await p.pdf({path: pdf, width: w + 'px', height: h + 'px', printBackground: true, pageRanges: '1'});
  }
  await b.close();
})();
