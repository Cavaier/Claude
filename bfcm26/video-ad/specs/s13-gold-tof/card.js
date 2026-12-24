const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch();
 for (const [f,o] of [[process.argv[2],'lk.png'],[process.argv[3],'lw.png']]) {
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(`<body style="margin:0;background:transparent"><img src="data:image/svg+xml;base64,${fs.readFileSync(f).toString('base64')}" style="position:absolute;left:50%;top:1480px;transform:translateX(-50%);width:200px"></body>`);
  await p.screenshot({ path: o, omitBackground: true }); }
 await b.close(); })();
