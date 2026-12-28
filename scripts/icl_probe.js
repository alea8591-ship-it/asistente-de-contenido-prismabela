const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport:{width:1280,height:900}});
  const reqs=[];
  p.on('response', async r => { const u=r.url(); if(!/\.(js|css|woff2?|svg)(\?|$)/.test(u)) reqs.push(r.status()+' '+r.request().method()+' '+u.slice(0,200)); });
  await p.goto(process.argv[2], {waitUntil:'networkidle', timeout:60000}).catch(e=>console.log('goto',e.message));
  await p.waitForTimeout(6000);
  await p.screenshot({path:'shot.png'});
  console.log(reqs.join('\n'));
  console.log('TEXT:', (await p.innerText('body')).slice(0,1500));
  await b.close();
})();
