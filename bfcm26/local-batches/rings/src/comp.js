const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const s=fs.readFileSync('/home/user/Claude/bfcm26/brand/cavaier-logo-black.svg').toString('base64');
for(const i of [1,2,3]){const g=fs.readFileSync(`F${i}.png`).toString('base64');
await p.setContent(`<body style="margin:0;position:relative;width:1080px;height:1920px"><img src="data:image/png;base64,${g}" style="width:1080px;display:block"><img src="data:image/svg+xml;base64,${s}" style="position:absolute;width:200px;left:440px;top:330px">`);await p.screenshot({path:`rings-${i}.png`})}await b.close()})()
