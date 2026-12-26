const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const url='http://localhost:'+(process.env.PORT||3340)+'/skripte?sub='
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']})
 try {
 for(const width of [375,1280]){
  const p=await b.newPage({viewport:{width,height:820},reducedMotion:'reduce'})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  const open=async(sub,level,title)=>{
   await p.goto(url+sub,{timeout:90000,waitUntil:'domcontentloaded'})
   await p.getByText(level,{exact:true}).first().click()
   await p.getByText(title,{exact:true}).first().click()
   console.log(width,sub,level,title)
  }
  for(const [level,m,q,t] of [['A',180,45,60],['B',150,35,40]]){
   await open('mat',level+' razina','p00b')
   const mat=p.frameLocator("iframe[srcdoc]")
   const text=mat.getByText(m+' minuta',{exact:false}).first()
   await text.waitFor({state:'attached',timeout:12000})
   for(const expected of [q+' zadataka',t+' bodova']) assert.ok((await mat.locator('body').innerText()).includes(expected))
   if(level==='A'){
    const inputs=mat.locator('#mat-score input')
    for(const [i,n] of [20,24,16].entries())await inputs.nth(i).fill(String(n))
    assert.equal(await mat.locator('#mat-total').innerText(),'60/60 · 100 %')
   }
   assert.ok(await mat.locator("body").evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  }
  for(const [level,id,needle] of [
   ['A','p00a','Pet polazišta za ponavljanje'],
   ['A','p18','Integrali nisu navedeni kao ishod'],
   ['A','p19','preskoči primjere s integralima'],
   ['A','p20','preskoči primjere s integralima'],
   ['B','p02','tri četvrtine početne cijene'],
   ['B','p16','medijan je 4']
  ]){
   await open('mat',level+' razina',id)
   const doc=p.frameLocator('iframe[srcdoc]')
   await doc.getByText(needle,{exact:false}).first().waitFor({state:'attached'})
   if(['p18','p19','p20'].includes(id)){
    await doc.locator('.tab[onclick="sw(2)"]').click()
    await doc.locator('#quiz-container .qo').first().click()
    await doc.locator('#quiz-container .qe.show').first().waitFor({timeout:8000})
   }
   if(level==='B')assert.equal(await doc.getByText('Vježba za samoprovjeru',{exact:true}).count(),4)
   assert.ok(await doc.locator('body').evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  }
  await open('eng','Viša razina','Dopunjavanje ponuđenim riječima')
  const frame=p.frameLocator('iframe[srcdoc]')
  const fields=frame.locator('li[data-k] select')
  await fields.first().waitFor({state:'attached'})
  for(let i=0;i<8;i++)assert.equal(await fields.nth(i).evaluate(el=>new Set([...el.options].map(x=>x.value).filter(Boolean)).size),13)
  await open('eng','Viša razina','Esej — bodovanje i greške')
  await frame.getByText(/manje od 70/).first().waitFor({state:'attached'})
  assert.match(await frame.locator('body').textContent(),/0 bodova za cijeli esej/)
  await p.addInitScript(()=>Object.defineProperty(window,'speechSynthesis',{value:undefined}))
  await open('eng','Niža razina','Listening strategije')
  await p.getByRole('tab',{name:/Practice/}).click()
  const tr=p.locator('#lq-a-transkript')
  assert.equal(await tr.evaluate(el=>el.hidden),true)
  await p.locator('#lq-a-play').click()
  await p.locator('#lq-a-fallback').click()
  assert.equal(await tr.evaluate(el=>el.hidden),false)
  for(let i=1;i<=5;i++){
   const choices=p.locator('#a'+i+'e').locator('..').locator('.rq-opt')
   assert.equal(await choices.count(),3)
   await choices.first().click()
  }
  await p.locator('#lq-a-score').waitFor()
  assert.match(await p.locator('#lq-a-num').innerText(),/^[0-5]\/5$/)
  assert.deepEqual(errors,[])
  await p.close()
  console.log('OK',width)
 }
 }finally{await b.close()}
})()
