// Statički pregled dvaju nizova po poglavlju. Ne izvršava kôd poglavlja.
const fs=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')
const root=path.resolve(process.argv[2])
const parser=require(require.resolve('@babel/parser',{paths:[root]}))
const dir=path.join(root,'app/skripte/data/hrv-components')
const names=/\b(?:var|const|let)\s+(DIAG_QUESTIONS|QUIZ|DIAG_Q|QZ_DATA|KVIZ_Q|DIAG0_Q|PRAV_QS|INTERP_QS)\s*=\s*(?=\[)/g
const report=[]
function get(node){
  if(!node)return undefined
  switch(node.type){
    case 'StringLiteral': case 'NumericLiteral':return node.value
    case 'TemplateLiteral':return node.quasis.map(q=>q.value.cooked).join('…')
    case 'ArrayExpression':return node.elements.map(get)
    case 'ObjectExpression':return Object.fromEntries(node.properties.map(p=>[p.key.name||p.key.value,get(p.value)]))
  }
}
function norm(s){return s.replace(/<[^>]*>/g,'').trim().normalize('NFC').replace(/\s+/g,' ')}
for(let i=1;i<=28;i++){
  const num=String(i).padStart(2,'0')
  const src=fs.readFileSync(path.join(dir,'poglavlje'+num+'.jsx'),'utf8')
  const data=Array.from(src.matchAll(names))
  assert.equal(data.length,2,num)
  for(const m of data){
    const from=m.index+m[0].length
    const to=from+src.slice(from).search(/^\s*\](?:;|\s*$)/m)
    const raw=src.slice(from,src.indexOf(']',to)+1)
    if(process.env.DEBUG)console.error(num,m[1],raw.slice(-50))
    const template=parser.parseExpression('`'+raw+'`')
    const js=template.quasis.map((q,i)=>{
      const expr=template.expressions[i]
      return q.value.cooked+(expr?'«'+raw.slice(expr.start-1,expr.end-1)+'»':'')
    }).join('')
    const items=get(parser.parseExpression(js))
    const invalid=[],duplicate=[],missing=[],review=[]
    let first=0
    for(const [idx,item] of items.entries()){
      const pos=idx+1
      const opts=item.opts||item.o||item.a
      const answer=item.correct??item.t??item.ans??item.c
      const why=item.e||item.exp
      if(!item.q||!Array.isArray(opts)||opts.length<2||!Number.isInteger(answer)||!opts[answer]||opts.some(s=>!s||!norm(s)))invalid.push(pos)
      if(answer===0)first++
      if(opts && new Set(opts.map(norm)).size!==opts.length)duplicate.push(pos)
      if(!why||!norm(why))missing.push(pos)
      if(/[.][?]|[?][.]/.test(item.q))review.push(pos)
    }
    report.push(['H'+num,m[1],items.length,first,invalid.join(' '),duplicate.join(' '),missing.length,review.join(' ')])
  }
}
console.log(['Poglavlje,Niz,Pitanja,Prva opcija u zapisu,Neispravan zapis,Isti tekst opcija,Bez polja e ili exp,Provjera interpunkcije',...report.map(r=>r.join(','))].join('\n'))
