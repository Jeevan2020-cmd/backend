// Render guide.html to PDF and report any page whose content runs into the footer.
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage();
  await p.goto('file://' + path.resolve('guide.html')); await p.evaluate(() => document.fonts.ready);
  const over = await p.evaluate(() => [...document.querySelectorAll('.page')].map((pg, i) => {
    const r = pg.getBoundingClientRect(); let m = 0;
    pg.querySelectorAll('*').forEach(e => { if (e.closest('.foot') || e.closest('.run') || getComputedStyle(e).position === 'absolute' && e.parentElement === pg) return;
      const q = e.getBoundingClientRect(); if (q.height) m = Math.max(m, q.bottom); });
    return { page: i + 1, spareMm: Math.round((r.bottom - 16 * 3.78 - m) / 3.78) };
  }).filter(x => x.spareMm < 2));
  console.log('tight/overflowing pages:', JSON.stringify(over));
  await p.pdf({ path: 'AI-Basics-Starter-Guide-JSandhu-AI.pdf', preferCSSPageSize: true, printBackground: true });
  await b.close();
})();
