// node card.js <out.png> : white logo 300 px, centred at y 1480, soft shadow
const { chromium } = require('playwright'), fs=require('fs'), path=require('path');
(async()=>{ const svg=fs.readFileSync(path.join(__dirname,'../../../brand/cavaier-logo-white.svg')).toString('base64');
const b=await chromium.launch(), p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(`<body style="margin:0;background:transparent"><img src="data:image/svg+xml;base64,${svg}" style="position:absolute;left:390px;top:1480px;width:300px;transform:translateY(-50%);filter:drop-shadow(0 0 22px rgba(50,30,20,.55)) drop-shadow(0 0 6px rgba(50,30,20,.25))">`);
await p.waitForTimeout(300); await p.screenshot({path:process.argv[2],omitBackground:true}); await b.close(); })();
