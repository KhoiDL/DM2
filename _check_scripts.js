const fs = require('fs');
const p = 'frontend/index.html';
const b = fs.readFileSync(p);
console.log('bytes', b.length);
console.log('start', JSON.stringify(b.slice(0, 24).toString('utf8')));
const html = b.toString('utf8');
const re = /<script>([\s\S]*?)<\/script>/g;
let m, i = 0;
while ((m = re.exec(html))) {
  i++;
  const code = m[1];
  const line = html.slice(0, m.index).split('\n').length;
  console.log('script', i, 'len', code.length, 'starts near line', line);
  try {
    new Function(code);
    console.log('  parse OK');
  } catch (e) {
    console.log('  PARSE FAIL', e.message);
  }
}
console.log('scripts found', i);
