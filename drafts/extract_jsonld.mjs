// Extract the three JSON-LD consts from a .astro file (plain object literals)
// and dump them as JSON so the Python assembler can re-emit them verbatim.
import fs from 'fs';

const file = process.argv[2];
const src = fs.readFileSync(file, 'utf8');

function grab(name) {
  const re = new RegExp('const ' + name + ' = (\\{.*?\\n\\};)', 's');
  const m = src.match(re);
  if (!m) throw new Error('const not found: ' + name);
  return eval('(' + m[1].replace(/;$/, '') + ')');
}

const out = {
  articleJsonLd: grab('articleJsonLd'),
  breadcrumbJsonLd: grab('breadcrumbJsonLd'),
  faqJsonLd: grab('faqJsonLd'),
};
process.stdout.write(JSON.stringify(out, null, 2));
