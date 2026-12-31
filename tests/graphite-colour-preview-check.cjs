const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { chromium } = require('playwright');
const { PNG } = require('pngjs');

const out = path.resolve('artifacts/graphite-colour-check');
fs.mkdirSync(out, { recursive: true });
function sha(buffer) { return crypto.createHash('sha256').update(buffer).digest('hex'); }
function counts(vox) {
  return Object.fromEntries(Object.entries(vox).map(([key,chunks]) => [key,chunks.join(' ').trim().split(/\s+/).filter(Boolean).length]));
}
function verifyTokens(model) {
  const bad=[];
  for(const [part,chunks] of Object.entries(model.vox)) for(const token of chunks.join(' ').trim().split(/\s+/).filter(Boolean)) {
    if(token.length!==7){bad.push({part,token,reason:'length'});continue;}
    const x=parseInt(token[0],36), y=parseInt(token[1],36), z=parseInt(token.slice(2,4),10);
    const dx=parseInt(token[4],36), dy=parseInt(token[5],36), dz=parseInt(token[6],36);
    if([x,y,z,dx,dy,dz].some(Number.isNaN)||x+dx>23||y+dy>29||z+dz>100||dx<1||dy<1||dz<1) bad.push({part,token,reason:'bounds'});
  }
  return bad;
}
async function readSource(url) {
  const [mr,hr]=await Promise.all([fetch(new URL('voxel-model.json',url)),fetch(new URL('',url))]);
  if(!mr.ok||!hr.ok) throw new Error('Source HTTP failure '+mr.status+'/'+hr.status+' at '+url);
  return {model:await mr.json(),html:await hr.text()};
}
function watch(page,logs) {
  page.on('console',m=>{if(m.type()==='error')logs.errors.push({type:'console',message:m.text()});});
  page.on('pageerror',e=>logs.errors.push({type:'pageerror',message:e.message}));
  page.on('requestfailed',r=>logs.failures.push({url:r.url(),error:r.failure()?.errorText||'unknown'}));
  page.on('response',r=>{const p=new URL(r.url()).pathname;if(r.status()>=400&&!(p==='/favicon.ico'&&r.status()===404))logs.httpFailures.push({status:r.status(),url:r.url()});});
}
async function readyPage(browser,url,viewport,dpr,mobile,logs) {
  const context=await browser.newContext({viewport,deviceScaleFactor:dpr,isMobile:mobile,hasTouch:mobile});
  const page=await context.newPage();
  page.setDefaultTimeout(15000);page.setDefaultNavigationTimeout(30000);watch(page,logs);
  await page.goto(url,{waitUntil:'commit'});
  await page.waitForFunction(()=>{const s=document.querySelector('#status')?.textContent||'';return s.startsWith('Updated voxel source loaded')||s.startsWith('Viewer failed:');},{timeout:45000});
  await page.waitForTimeout(1800);
  const state=await page.evaluate(()=>{const c=document.querySelector('canvas');return {title:document.title,status:document.querySelector('#status')?.textContent?.trim()||null,canvasCount:document.querySelectorAll('canvas').length,canvasSize:c?{width:c.width,height:c.height}:null};});
  if(state.canvasCount!==1||!state.status?.startsWith('Updated voxel source loaded')||!(state.canvasSize?.width>0&&state.canvasSize?.height>0))throw new Error('3D viewer not ready: '+JSON.stringify(state));
  return {context,page,state};
}
async function drag(page,dx,dy=0) {
  const sx=dx>300?400:640,sy=380;
  await page.mouse.move(sx,sy);await page.mouse.down();await page.mouse.move(sx+dx,sy+dy,{steps:18});await page.mouse.up();await page.waitForTimeout(700);
}
async function captureViews(browser,label,url,logs) {
  const dir=path.join(out,label);fs.mkdirSync(dir,{recursive:true});
  const views=[['front-three-quarter',0,0],['front',79,0],['rear',479,0],['left-side',279,0],['right-side',-121,0],['top',79,125],['rear-three-quarter',400,0]];
  const result={};
  for(const [name,dx,dy] of views) {
    const {context,page,state}=await readyPage(browser,url,{width:1280,height:800},1,false,logs);
    if(dx!==0||dy!==0)await drag(page,dx,dy);
    const file=path.join(dir,name+'.png'),png=await page.screenshot({path:file,fullPage:true,timeout:30000});
    result[name]={file:path.relative(out,file),sha256:sha(png),bytes:png.length,status:state.status,canvas:state.canvasSize};
    await context.close();
  }
  const {context,page,state}=await readyPage(browser,url,{width:1280,height:800},1,false,logs);
  const before=await page.screenshot();await drag(page,165,25);
  const orbit=await page.screenshot({path:path.join(dir,'orbit-check.png'),timeout:30000});
  await page.mouse.move(640,400);await page.mouse.wheel(0,-500);await page.waitForTimeout(800);
  const zoom=await page.screenshot({path:path.join(dir,'zoom-check.png'),timeout:30000});
  result.interaction={orbitChanged:sha(before)!==sha(orbit),zoomChanged:sha(orbit)!==sha(zoom),orbitSha:sha(orbit),zoomSha:sha(zoom),status:state.status};
  await context.close();return result;
}
async function capturePhone(browser,label,url,logs) {
  const {context,page,state}=await readyPage(browser,url,{width:701,height:444},2,true,logs);
  const file=path.join(out,label,'phone-landscape-dpr2.png'),png=await page.screenshot({path:file,fullPage:true,timeout:30000});
  await context.close();
  return {file:path.relative(out,file),sha256:sha(png),bytes:png.length,viewport:{width:701,height:444},deviceScaleFactor:2,canvas:state.canvasSize,status:state.status};
}
function sideBySide(aPath,bPath,outPath) {
  const a=PNG.sync.read(fs.readFileSync(aPath)),b=PNG.sync.read(fs.readFileSync(bPath));
  if(a.width!==b.width||a.height!==b.height)throw new Error('Matched screenshot dimensions differ.');
  const gap=8,c=new PNG({width:a.width+b.width+gap,height:a.height});
  PNG.bitblt(a,c,0,0,a.width,a.height,0,0);PNG.bitblt(b,c,0,0,b.width,b.height,a.width+gap,0);
  for(let y=0;y<c.height;y++)for(let x=a.width;x<a.width+gap;x++){const i=(c.width*y+x)*4;c.data[i]=30;c.data[i+1]=38;c.data[i+2]=48;c.data[i+3]=255;}
  fs.writeFileSync(outPath,PNG.sync.write(c));
}
async function main() {
  const beforeUrl=process.env.BASELINE_URL,afterUrl=process.env.CANDIDATE_URL;
  if(!beforeUrl||!afterUrl)throw new Error('Both BASELINE_URL and CANDIDATE_URL are required.');
  const [beforeSource,afterSource]=await Promise.all([readSource(beforeUrl),readSource(afterUrl)]);
  const a=beforeSource.model,b=afterSource.model;
  if(JSON.stringify(a.vox)!==JSON.stringify(b.vox))throw new Error('STOP: voxel geometry changed.');
  if(JSON.stringify(a.gridSize)!==JSON.stringify(b.gridSize)||a.voxelSize!==b.voxelSize||JSON.stringify(a.mirror)!==JSON.stringify(b.mirror))throw new Error('STOP: grid or mirror data changed.');
  for(const k of Object.keys(a.materials))if(k!=='a'&&k!=='c'&&JSON.stringify(a.materials[k])!==JSON.stringify(b.materials[k]))throw new Error('Unauthorised material change: '+k);
  const badA=verifyTokens(a),badB=verifyTokens(b);if(badA.length||badB.length)throw new Error('Malformed or out-of-range voxel token found.');
  const countA=counts(a.vox),countB=counts(b.vox);if(JSON.stringify(countA)!==JSON.stringify(countB))throw new Error('Part token counts changed.');
  const changed=['a','c'].filter(k=>JSON.stringify(a.materials[k])!==JSON.stringify(b.materials[k]));
  if(changed.length!==2)throw new Error('Expected body and orange material changes only.');
  for(const term of ['EffectComposer','UnrealBloomPass','OutputPass','environmentGround'])if(!afterSource.html.includes(term))throw new Error('Missing viewer feature '+term);

  const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--disable-dev-shm-usage']});
  const logs={errors:[],failures:[],httpFailures:[]};
  try {
    const before=await captureViews(browser,'before',beforeUrl,logs);
    const after=await captureViews(browser,'after',afterUrl,logs);
    const phoneBefore=await capturePhone(browser,'before',beforeUrl,logs);
    const phoneAfter=await capturePhone(browser,'after',afterUrl,logs);
    const compareDir=path.join(out,'side-by-side');fs.mkdirSync(compareDir,{recursive:true});
    for(const name of ['front-three-quarter','front','rear','left-side','right-side','top','rear-three-quarter'])
      sideBySide(path.join(out,'before',name+'.png'),path.join(out,'after',name+'.png'),path.join(compareDir,name+'.png'));
    sideBySide(path.join(out,'before','phone-landscape-dpr2.png'),path.join(out,'after','phone-landscape-dpr2.png'),path.join(compareDir,'phone-landscape-dpr2.png'));
    const result={
      baseline:{version:a.version,materials:{a:a.materials.a,c:a.materials.c},partCounts:countA,mirroredBlocks:2236,captures:before,phone:phoneBefore},
      candidate:{version:b.version,materials:{a:b.materials.a,c:b.materials.c},partCounts:countB,mirroredBlocks:2236,captures:after,phone:phoneAfter},
      geometry:{voxByteEquivalent:JSON.stringify(a.vox)===JSON.stringify(b.vox),gridAndMirrorUnchanged:true,partCountsUnchanged:true,malformedOrOutOfRange:{before:badA.length,after:badB.length}},
      onlyMaterialGroupsChanged:changed,
      browser:{viewport:{width:1280,height:800},browserErrors:logs.errors,failedRequests:logs.failures,httpFailures:logs.httpFailures},
      note:'Phone-sized browser emulation is software Chromium at DPR 2, not a physical Android phone test. Each camera capture uses a fresh page for a matched starting position.'
    };
    result.passed=logs.errors.length===0&&logs.failures.length===0&&logs.httpFailures.length===0&&Object.keys(after).filter(k=>k!=='interaction').length===7&&after.interaction.orbitChanged&&after.interaction.zoomChanged;
    fs.writeFileSync(path.join(out,'result.json'),JSON.stringify(result,null,2));
    console.log(JSON.stringify(result,null,2));if(!result.passed)process.exitCode=1;
  } finally {await browser.close();}
}
main().catch(e=>{fs.writeFileSync(path.join(out,'fatal-error.txt'),e.stack||e.message);console.error(e);process.exitCode=1;});
