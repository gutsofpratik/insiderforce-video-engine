/* Capture actual Chromium browser states with CDP timestamps. Called by record_footage_clip.py. */
const fs = require('node:fs');
const path = require('node:path');
const { performance } = require('node:perf_hooks');

async function main() {
  const config = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const puppeteer = require(config.puppeteer_module);
  const browser = await puppeteer.launch({executablePath: config.browser, headless: true, timeout: 15000,
    args: ['--hide-scrollbars', '--force-device-scale-factor=1']});
  try {
    const page = await browser.newPage();
    await page.setViewport({width: config.width, height: config.height, deviceScaleFactor: 1});
    await page.goto(config.url, {waitUntil: 'networkidle2', timeout: 45000});
    await new Promise(resolve => setTimeout(resolve, config.wait_ms));
    await page.evaluate(y => { document.documentElement.style.scrollBehavior = 'auto'; window.scrollTo(0, y); }, config.scroll_start);
    const session = await page.createCDPSession();
    const frames = [];
    const events = [];
    let accepting = true;
    let start = performance.now();
    session.on('Page.screencastFrame', async event => {
      if (accepting) {
        const file = `capture_${String(frames.length).padStart(6, '0')}.jpg`;
        fs.writeFileSync(path.join(config.frames_dir, file), Buffer.from(event.data, 'base64'));
        frames.push({file, elapsed_ms: performance.now() - start,
          browser_timestamp: event.metadata.timestamp ?? null});
      }
      await session.send('Page.screencastFrameAck', {sessionId: event.sessionId}).catch(() => {});
    });
    start = performance.now();
    await session.send('Page.startScreencast', {format: 'jpeg', quality: 95,
      maxWidth: config.width, maxHeight: config.height, everyNthFrame: 1});
    const before = await page.evaluate(() => ({scroll_y: window.scrollY, title: document.title, url: location.href}));
    const pending = config.actions.map(action => ({...action, done: false}));
    while (performance.now() - start < config.duration_ms) {
      const elapsed = performance.now() - start;
      const progress = Math.max(0, Math.min(1, (elapsed - 300) / Math.max(1, config.duration_ms - 600)));
      const eased = progress * progress * (3 - 2 * progress);
      await page.evaluate(y => window.scrollTo(0, y), config.scroll_start + eased * config.scroll_px);
      for (const action of pending) {
        if (!action.done && elapsed >= action.at_sec * 1000) {
          if (action.type !== 'click' || typeof action.selector !== 'string') throw new Error('Only explicit selector click actions are supported');
          const element = await page.$(action.selector);
          if (!element) throw new Error(`Capture action target not found: ${action.selector}`);
          const beforeText = await element.evaluate(node => node.innerText ?? node.textContent);
          await element.click();
          await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => resolve())));
          const afterText = await page.$eval(action.selector, node => node.innerText ?? node.textContent).catch(() => null);
          action.done = true;
          events.push({type: 'click', selector: action.selector, actual_elapsed_ms: performance.now() - start,
            before_text: beforeText, after_text: afterText});
        }
      }
      await new Promise(resolve => setTimeout(resolve, 1000 / config.request_fps));
    }
    const after = await page.evaluate(() => ({scroll_y: window.scrollY, title: document.title, url: location.href}));
    await session.send('Page.stopScreencast');
    accepting = false;
    if (frames.length < 2) throw new Error('Browser emitted fewer than two frames; no recording created');
    if (pending.some(action => !action.done)) throw new Error('An action lies outside the captured duration');
    fs.writeFileSync(config.result_file, JSON.stringify({frames, events, before, after,
      duration_ms: performance.now() - start,
      method: 'CDP Page.startScreencast of actual browser viewport; variable source cadence'}, null, 2));
  } finally {
    await browser.close();
  }
}
main().catch(error => {process.stderr.write(error.stack + '\n'); process.exitCode = 1;});
