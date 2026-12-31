const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2400,height:420}});
const s=fs.readFileSync('/home/user/Claude/bfcm26/brand/cavaier-logo-white.svg').toString('base64');
await p.setContent(`<body style="margin:0;background:#000;display:flex;align-items:center;justify-content:center;height:420px"><img src="data:image/svg+xml;base64,${s}" style="width:1500px">`);await p.screenshot({path:'mask.png'});await b.close()})()
