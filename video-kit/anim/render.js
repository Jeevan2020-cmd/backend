// node render.js <startFrame> <endFrame> <outDir>   (or: node render.js times t1,t2,... <outDir>)
// Screenshots the transparent overlay at 30000/1001 fps into numbered PNGs.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const FPS = 30000 / 1001;
(async () => {
  const args = process.argv.slice(2);
  let frames, outDir;
  if (args[0] === 'times') { frames = args[1].split(',').map(t => ({ t: +t, name: 't' + t })); outDir = args[2]; }
  else { const a = +args[0], b = +args[1]; outDir = args[2]; frames = []; for (let i = a; i < b; i++) frames.push({ t: i / FPS, name: String(i).padStart(5, '0') }); }
  fs.mkdirSync(outDir, { recursive: true });
  const br = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve('index.html'));
  await p.evaluate(() => window.__ready);
  for (const f of frames) {
    await p.evaluate(t => window.seekTo(t), f.t);
    await p.screenshot({ path: path.join(outDir, f.name + '.png'), omitBackground: true });
  }
  await br.close();
})();
