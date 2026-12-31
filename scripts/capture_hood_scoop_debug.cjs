const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const out='web-viewer/captures';
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const results=[];
 for(const view of ['side','front','angled']){
  const page=await browser.newPage({viewport:{width:720,height:480},deviceScaleFactor:1});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  page.on('requestfailed',r=>errors.push('request failed: '+r.url()));
  const url='http://127.0.0.1:8000/experiment/index.html?view='+view+'&focus=scoop&clean=1&debug=layers';
  await page.goto(url,{waitUntil:'networkidle',timeout:90000});
  await page.waitForFunction(()=>document.querySelector('#status')?.textContent.includes('Layer debug loaded'),null,{timeout:90000});
  await page.waitForFunction(()=>document.querySelector('#debug-legend')!==null,null,{timeout:30000});
  await page.waitForTimeout(1200);
  await page.addStyleTag({content:'#bar,#status{display:none!important}'});
  const file=path.join(out,'debug-'+view+'.png');
  await page.screenshot({path:file});
  results.push({view,file,bytes:fs.statSync(file).size,errors});
  await page.close();
 }
 await browser.close();
 fs.writeFileSync(path.join(out,'debug-check.json'),JSON.stringify(results,null,2));
 console.log(JSON.stringify(results,null,2));
 if(results.some(r=>r.errors.length))process.exitCode=1;
})().catch(e=>{console.error(e);process.exit(1);});
