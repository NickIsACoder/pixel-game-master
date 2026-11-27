// Package the two known CommonJS outputs into an offline browser file. No network/CDN.
const fs=require('node:fs'),path=require('node:path');const root=path.join(__dirname,'..');
const modules=['core','world'].map(n=>`${JSON.stringify('./'+n)}:function(module,exports,require){\n${fs.readFileSync(path.join(root,'dist',n+'.js'),'utf8')}\n}`).join(',\n');
const loader=`const mods={${modules}},cache={};function require(n){if(!cache[n]){const m={exports:{}};cache[n]=m;mods[n](m,m.exports,require);}return cache[n].exports;}\n`;
const html=fs.readFileSync(path.join(__dirname,'page.html'),'utf8').replace('/* BUNDLE */',()=>loader+fs.readFileSync(path.join(__dirname,'app.js'),'utf8'));
fs.writeFileSync(path.join(__dirname,'play.html'),html);
