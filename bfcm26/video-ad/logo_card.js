const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const svg = fs.readFileSync(process.argv[2]).toString('base64');
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(`<html><body style="margin:0;background:transparent"><img src="data:image/svg+xml;base64,${svg}" style="position:absolute;left:64px;top:50%;transform:translateY(-50%);width:170px"></body></html>`);
  await p.screenshot({ path: process.argv[3], omitBackground: true }); await b.close();
})();
