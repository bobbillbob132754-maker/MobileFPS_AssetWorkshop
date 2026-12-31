const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const out='web-viewer/captures';
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const results=[];
 for(const state of ['current','experiment']){
  for(const view of ['side','front','top','whole-car']){
   const page=await browser.newPage({viewport:{width:720,height:405},deviceScaleFactor:1});
   const errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
   page.on('requestfailed',r=>errors.push('request failed: '+r.url()));
   const suffix=view==='whole-car'?'':('&view='+view+'&focus=scoop&clean=1');
   const url='http://127.0.0.1:8000/'+state+'/index.html'+(suffix?'?'+suffix.slice(1):'');
   await page.goto(url,{waitUntil:'networkidle',timeout:90000});
   await page.waitForFunction(()=>document.querySelector('#status')?.textContent.includes('scoop instances'),null,{timeout:90000});
   await page.waitForTimeout(1800);
   await page.addStyleTag({content:'#bar,#status{display:none!important}'});
   const file=path.join(out,state+'-'+(view==='whole-car'?'whole-car':view)+'.png');
   await page.screenshot({path:file});
   const hash=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
   results.push({state,view,hash,errors});
   if(view==='whole-car'){
    const canvas=page.locator('canvas');
    await page.mouse.move(350,240);await page.mouse.down();await page.mouse.move(430,255,{steps:8});await page.mouse.up();await page.waitForTimeout(500);
    const orbitPath=path.join(out,state+'-orbit-check.png');await page.screenshot({path:orbitPath});
    await page.mouse.wheel(0,-180);await page.waitForTimeout(500);
    const zoomPath=path.join(out,state+'-zoom-check.png');await page.screenshot({path:zoomPath});
    results.push({state,view:'orbit/zoom',orbitBytes:fs.statSync(orbitPath).size,zoomBytes:fs.statSync(zoomPath).size});
   }
   await page.close();
  }
 }
 await browser.close();
 fs.writeFileSync(path.join(out,'browser-check.json'),JSON.stringify(results,null,2));
 console.log(JSON.stringify(results,null,2));
 if(results.some(r=>r.errors&&r.errors.length))process.exitCode=1;
})().catch(e=>{console.error(e);process.exit(1);});
