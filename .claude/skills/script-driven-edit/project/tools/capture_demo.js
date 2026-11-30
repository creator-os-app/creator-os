// Records the cekat.ai hero chat demo for one industry tab as an MP4 (phone-sized viewport).
// usage: node tools/capture_demo.js <tab> <seconds> <out.mp4>
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
(async () => {
  const [tab, secs, out] = [process.argv[2], +process.argv[3], process.argv[4]];
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cap-'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 430, height: 932 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  await p.goto('https://cekat.ai/en', { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
  const box0 = await p.evaluate((tab) => {
    const s = document.querySelector(`[data-industry-tab-tooltip="${tab}"]`);
    if (s) (s.closest('button') || s.parentElement).click();
    const g = document.querySelector('[aria-label="Cekat AI conversation demo"]');
    g.scrollIntoView({ block: 'center' });
    return true;
  }, tab);
  await p.waitForTimeout(300);
  // clip to the phone frame: the element that holds the message input
  const box = await p.evaluate(() => {
    const g = document.querySelector('[aria-label="Cekat AI conversation demo"]');
    const inp = [...g.querySelectorAll('*')].find(e => /Try Cekat for your business/.test(e.textContent) && e.children.length === 0) || g;
    let el = inp; let best = g;
    while (el && el !== g) { const r = el.getBoundingClientRect(); if (r.height > 350 && r.width > 250) { best = el; break; } el = el.parentElement; }
    const r = best.getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height };
  });
  console.log('clip', JSON.stringify(box));
  const t0 = Date.now(); const times = []; let i = 0;
  while (Date.now() - t0 < secs * 1000) {
    await p.screenshot({ path: `${tmp}/f${String(i++).padStart(5, '0')}.png`, clip: box });
    times.push((Date.now() - t0) / 1000);
  }
  await b.close();
  // write concat list with real per-frame durations so playback runs at true speed
  let list = '';
  for (let k = 0; k < i; k++) { const d = (k + 1 < i ? times[k + 1] : times[k] + 0.1) - times[k]; list += `file '${tmp}/f${String(k).padStart(5, '0')}.png'\nduration ${d.toFixed(3)}\n`; }
  fs.writeFileSync(`${tmp}/list.txt`, list);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${tmp}/list.txt`, '-vf', 'fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '16', out]);
  fs.rmSync(tmp, { recursive: true });
  console.log('frames', i, 'avg fps', (i / secs).toFixed(1), '->', out);
})();
