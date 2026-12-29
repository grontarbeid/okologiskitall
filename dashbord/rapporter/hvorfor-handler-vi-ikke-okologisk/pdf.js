// Gjør HTML-filen om til PDF. Stopper hvis skriftene mangler, eller hvis innholdet på en side ikke får plass.
// Bruk: node pdf.js inn.html ut.pdf   (lag_rapport.py kjører dette)
const { chromium } = require('playwright');
(async () => {
  const [inn, ut] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + inn, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const mangler = await p.evaluate(() => {
    const c = document.createElement('canvas').getContext('2d');
    const bredde = skrift => { c.font = '40px ' + skrift; return c.measureText('Hvorfor handler vi økologisk?').width; };
    return ['Inter', 'Inter Display'].filter(s => bredde(`"${s}", monospace`) === bredde('monospace'));
  });
  const lange = await p.evaluate(() => [...document.querySelectorAll('.side')].map((s, i) => {
    const inn = s.querySelector('.inn'); if (!inn) return null;
    const mm = 96 / 25.4, bunn = s.getBoundingClientRect().bottom - 13 * mm;
    const maks = Math.max(...[...inn.querySelectorAll('*')].filter(e => !e.closest('svg') || e.tagName === 'svg').map(e => e.getBoundingClientRect().bottom));
    return { side: i + 1, mm: Math.round((maks - bunn) / mm * 10) / 10 };
  }).filter(x => x && x.mm > 0));
  if (mangler.length) console.error('Mangler skriften ' + mangler.join(' og '));
  for (const x of lange) console.error(`Side ${x.side} er ${x.mm} mm for lang. Kort ned teksten.`);
  if (!mangler.length && !lange.length) await p.pdf({ path: ut, printBackground: true, preferCSSPageSize: true, tagged: true, outline: true });
  await b.close();
  process.exit(mangler.length || lange.length ? 1 : 0);
})();
