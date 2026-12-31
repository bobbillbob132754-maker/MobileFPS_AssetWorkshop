const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { chromium } = require('playwright');

const outputDir = path.resolve('artifacts/daylight-browser-check');
fs.mkdirSync(outputDir, { recursive: true });

function findPreviewUrl() {
  // CI serves the exact committed viewer locally; this bypasses Vercel SSO and browser-sandbox limits.
  const suppliedUrl = process.env.PREVIEW_URL;
  if (suppliedUrl) {
    const parsed = new URL(suppliedUrl);
    if (!['http:', 'https:'].includes(parsed.protocol)) throw new Error('PREVIEW_URL must use HTTP or HTTPS.');
    return suppliedUrl;
  }
  // Fallback to the latest protected deployment recorded in progress history.
  const progress = fs.readFileSync('PROGRESS.md', 'utf8');
  const matches = progress.match(/https:\/\/[A-Za-z0-9.-]+\.vercel\.app\/\?_vercel_share=[A-Za-z0-9_-]+/g);
  if (!matches || matches.length === 0) {
    throw new Error('Could not find the corrected daylight preview share URL in PROGRESS.md.');
  }
  return matches[matches.length - 1];
}

function hash(buffer) {
  return crypto.createHash('sha256').update(buffer).digest('hex');
}

async function main() {
  const previewUrl = findPreviewUrl();
  const browserErrors = [];
  const failedRequests = [];
  const httpFailures = [];
  const captures = {};
  const browser = await chromium.launch({
    headless: true,
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--disable-dev-shm-usage']
  });

  try {
    const context = await browser.newContext({
      viewport: { width: 1280, height: 800 },
      deviceScaleFactor: 1
    });
    const page = await context.newPage();
    page.setDefaultTimeout(10000);
    page.setDefaultNavigationTimeout(20000);

    page.on('console', message => {
      if (message.type() === 'error') browserErrors.push({ type: 'console', message: message.text() });
    });
    page.on('pageerror', error => browserErrors.push({ type: 'pageerror', message: error.message }));
    page.on('requestfailed', request => failedRequests.push({
      url: request.url(),
      error: request.failure()?.errorText || 'unknown'
    }));
    page.on('response', response => {
      const responseUrl = new URL(response.url());
      const harmlessFavicon = responseUrl.pathname === '/favicon.ico' && response.status() === 404;
      if (response.status() >= 400 && !harmlessFavicon) httpFailures.push({ status: response.status(), url: response.url() });
    });

    let navigationError = null;
    try {
      await page.goto(previewUrl, { waitUntil: 'commit', timeout: 20000 });
      await page.waitForFunction(() => {
        const status = document.querySelector('#status')?.textContent || '';
        return status.startsWith('Updated voxel source loaded') || status.startsWith('Viewer failed:');
      }, { timeout: 30000 }).catch(error => { navigationError = error.message; });
    } catch (error) {
      navigationError = error.message;
    }
    await page.waitForTimeout(7000);

    const state = await page.evaluate(() => {
      const canvas = document.querySelector('canvas');
      const status = document.querySelector('#status');
      return {
        title: document.title,
        status: status ? status.textContent.trim() : null,
        canvasCount: document.querySelectorAll('canvas').length,
        canvasSize: canvas ? { width: canvas.width, height: canvas.height } : null,
        resetButton: Boolean(document.querySelector('#reset'))
      };
    }).catch(error => ({ evaluationError: error.message }));

    const defaultShot = await page.screenshot({ path: path.join(outputDir, '00-default.png'), fullPage: true, timeout: 20000 });
    captures.default = { file: '00-default.png', sha256: hash(defaultShot), bytes: defaultShot.length };

    const ready = state.canvasCount === 1 &&
      state.canvasSize?.width > 0 &&
      typeof state.status === 'string' &&
      state.status.startsWith('Updated voxel source loaded');

    async function resetCamera() {
      const reset = page.locator('#reset');
      if (await reset.count()) {
        await reset.click();
        await page.waitForTimeout(700);
      }
    }

    async function drag(dx, dy = 0) {
      const startX = dx > 300 ? 400 : 640;
      const startY = 380;
      await page.mouse.move(startX, startY);
      await page.mouse.down();
      await page.mouse.move(startX + dx, startY + dy, { steps: 18 });
      await page.mouse.up();
      await page.waitForTimeout(900);
    }

    if (ready) {
      await resetCamera();
      const beforeOrbit = await page.screenshot();
      await drag(165, 25);
      const afterOrbit = await page.screenshot({ path: path.join(outputDir, 'orbit-check.png'), timeout: 20000 });
      captures.orbit = {
        file: 'orbit-check.png',
        changedPixelsExpected: hash(beforeOrbit) !== hash(afterOrbit),
        beforeSha256: hash(beforeOrbit),
        afterSha256: hash(afterOrbit)
      };

      const views = [
        ['front-three-quarter', 0, 0],
        ['front', 79, 0],
        ['rear', 479, 0],
        ['left-side', 279, 0],
        ['right-side', -121, 0],
        ['top', 79, 125],
        ['rear-three-quarter', 400, 0]
      ];
      for (const [name, dx, dy] of views) {
        await resetCamera();
        if (dx !== 0 || dy !== 0) await drag(dx, dy);
        const shot = await page.screenshot({ path: path.join(outputDir, name + '.png'), fullPage: true, timeout: 20000 });
        captures[name] = { file: name + '.png', sha256: hash(shot), bytes: shot.length };
      }

      await resetCamera();
      const beforeZoom = await page.screenshot();
      await page.mouse.move(640, 400);
      await page.mouse.wheel(0, -500);
      await page.waitForTimeout(1000);
      const afterZoom = await page.screenshot({ path: path.join(outputDir, 'zoom-check.png'), timeout: 20000 });
      captures.zoom = {
        file: 'zoom-check.png',
        changedPixelsExpected: hash(beforeZoom) !== hash(afterZoom),
        beforeSha256: hash(beforeZoom),
        afterSha256: hash(afterZoom)
      };
    }

    const result = {
      preview: new URL(previewUrl).origin,
      viewport: { width: 1280, height: 800 },
      navigationError,
      page: state,
      webglViewerReady: ready,
      captures,
      orbitAndZoom: ready ? {
        sevenViewsCaptured: Object.keys(captures).filter(key => !['default', 'zoom', 'orbit'].includes(key)).length === 7,
        orbitChangedScreenshot: captures.orbit?.changedPixelsExpected === true,
        zoomChangedScreenshot: captures.zoom?.changedPixelsExpected === true
      } : { skipped: 'The page did not report a loaded 3D viewer.' },
      browserErrors,
      failedRequests,
      httpFailures
    };

    fs.writeFileSync(path.join(outputDir, 'result.json'), JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result, null, 2));

    const pass = ready &&
      browserErrors.length === 0 &&
      failedRequests.length === 0 &&
      httpFailures.length === 0 &&
      captures.orbit?.changedPixelsExpected === true &&
      captures.zoom?.changedPixelsExpected === true;

    if (!pass) process.exitCode = 1;
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  fs.writeFileSync(path.join(outputDir, 'fatal-error.txt'), error.stack || error.message);
  console.error(error);
  process.exitCode = 1;
});
