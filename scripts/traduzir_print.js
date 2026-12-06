// Tradução de prints de sites e redes sociais (regra do canal: texto de site em português ou com tradução na tela).
// Apaga os blocos de texto do print original e escreve o texto traduzido no mesmo lugar, com fonte, tamanho, cor e
// espaçamento parecidos com os do site (como a tradução automática do navegador). Também devolve os retângulos do trecho
// que o marca-texto vai grifar (frações da imagem), já com as palavras inteiras.
// uso: node scripts/traduzir_print.js spec.json saida.png
// spec = { img, size, blocks: [{ clear: [[x, y, w, h], ...], bg, x, y, w, h (corta o que passar), html, font, weight, size, lh, color, paras: [...], pgap, ls }],
//          hl: { block, phrase } }
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [specF, out] = process.argv.slice(2);
  const S = JSON.parse(fs.readFileSync(specF, 'utf8'));
  const img = path.resolve(S.img), size = S.size;
  const fonts = fs.readdirSync('mg/fonts/web').map(f => {
    const m = f.match(/^(.*)-latin-(\d+)-normal\.woff2$/);
    const fam = m[1].split('-').map(w => w[0].toUpperCase() + w.slice(1)).join(' ');
    return `@font-face{font-family:'${fam}';font-weight:${m[2]};src:url(file://${path.resolve('mg/fonts/web', f)})}`;
  }).join('\n');
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  let html = `<!doctype html><html><head><meta charset="utf-8"><style>${fonts}
    html,body{margin:0}#c{position:relative;width:${size[0]}px;height:${size[1]}px;background:url(file://${img}) 0 0/100% 100%}
    .clr{position:absolute}.b{position:absolute;margin:0}.b p{margin:0}</style></head><body><div id="c">`;
  S.blocks.forEach((b, i) => {
    (b.clear || []).forEach(([x, y, w, h]) => { html += `<div class="clr" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;background:${b.bg}"></div>`; });
    html += `<div class="b" id="b${i}" style="left:${b.x}px;top:${b.y}px;width:${b.w}px;${b.h ? `height:${b.h}px;overflow:hidden;` : ''}font-family:'${b.font}';font-weight:${b.weight || 400};` +
      `font-size:${b.size}px;line-height:${b.lh}px;color:${b.color};letter-spacing:${b.ls || 0}px;text-align:${b.align || 'left'};` +
      `-webkit-font-smoothing:antialiased">` + b.paras.map((p, k) => `<p style="margin-top:${k ? (b.pgap || 0) : 0}px">${b.html ? p : esc(p)}</p>`).join('') + `</div>`;
  });
  html += `</div></body></html>`;
  const tmp = out.replace(/\.png$/, '') + '.html'; fs.writeFileSync(tmp, html);
  const br = await chromium.launch(); const pg = await br.newPage({ viewport: { width: size[0], height: size[1] }, deviceScaleFactor: 1 });
  await pg.goto('file://' + path.resolve(tmp)); await pg.evaluate(() => document.fonts.ready);
  await pg.screenshot({ path: out, clip: { x: 0, y: 0, width: size[0], height: size[1] } });
  const res = {};
  if (S.hl) {
    res.lines = await pg.evaluate(({ block, phrase, W, H }) => {
      const root = document.getElementById('b' + block), walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      let n; while ((n = walker.nextNode())) {
        const i = n.data.indexOf(phrase); if (i < 0) continue;
        const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + phrase.length);
        const rows = {};
        for (const q of r.getClientRects()) { const k = Math.round(q.top); (rows[k] = rows[k] || []).push(q); }
        return Object.values(rows).map(qs => {
          const x0 = Math.min(...qs.map(q => q.left)), x1 = Math.max(...qs.map(q => q.right));
          const y0 = Math.min(...qs.map(q => q.top)), y1 = Math.max(...qs.map(q => q.bottom));
          return [x0 / W, y0 / H, x1 / W, y1 / H].map(v => +v.toFixed(4));
        });
      }
      return null;
    }, { ...S.hl, W: size[0], H: size[1] });
  }
  res.blocks = await pg.evaluate(n => [...Array(n).keys()].map(i => { const r = document.getElementById('b' + i).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); }), S.blocks.length);
  console.log(JSON.stringify(res));
  fs.unlinkSync(tmp); await br.close();
})();
