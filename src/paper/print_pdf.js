// Print paper/paper.html to paper/paper.pdf with the pre-installed Chromium (Playwright for Node).
// Usage: node src/paper/print_pdf.js <in.html> <out.pdf>
const { chromium } = require('playwright');
(async () => {
  const [inp, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + require('path').resolve(inp), { waitUntil: 'load' });
  await p.pdf({ path: out, format: 'Letter', printBackground: true,
                margin: { top: '0.8in', bottom: '0.8in', left: '0.85in', right: '0.85in' } });
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
