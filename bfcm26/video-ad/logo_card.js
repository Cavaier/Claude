// Sharp logo card (1080x1920, transparent) from the official SVG.
// usage: node logo_card.js <logo.svg> <out.png> [top|left]   (default top: centred, y 300, 150 px wide)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const svg = fs.readFileSync(process.argv[2]).toString('base64');
  const pos = process.argv[4] === 'left'
    ? 'left:64px;top:50%;transform:translateY(-50%);width:170px'
    : 'left:50%;top:300px;transform:translateX(-50%);width:150px';
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(`<html><body style="margin:0;background:transparent"><img src="data:image/svg+xml;base64,${svg}" style="position:absolute;${pos}"></body></html>`);
  await p.screenshot({ path: process.argv[3], omitBackground: true }); await b.close();
})();
