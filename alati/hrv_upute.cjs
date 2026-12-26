// PORT=3352 node alati/hrv_upute.cjs put/do/vjezbe2027.json
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const chapters = require(require('node:path').resolve(process.argv[2]))
async function verify(browser, width) {
 const page = await browser.newPage({viewport:{width,height:830}, reducedMotion:'reduce'})
 const errors = []
 page.on('pageerror', e => errors.push(e.message))
 let count=0
 const field=page.locator('#hrv-odgovor')
 const select=page.getByLabel('Odaberi zadatak')
 const hint=page.locator('details').filter({has:page.getByText('Kako pristupiti zadatku?',{exact:true})})
 for(const [slug, chapter] of Object.entries(chapters)){
   const path=slug+(Number(slug.slice(1))<=28?'/vjezbe':'')
   await page.goto('http://localhost:'+(process.env.PORT||3352)+'/skripte/hrv/'+path,{waitUntil:'domcontentloaded',timeout:120000})
   for(const [i,t] of chapter.tasks.entries()){
     if(!/^H\d{2}-/.test(t.id))continue
     await select.selectOption(String(i))
     await page.getByText(t.q,{exact:true}).first().waitFor()
     assert.equal(await hint.evaluate(el=>el.open),false,t.id)
     await field.fill('Pokušaj '+t.id)
     await hint.locator('summary').click()
     assert.equal(await hint.locator('p').innerText(),t.hint,t.id)
     assert.equal(await field.inputValue(),'Pokušaj '+t.id)
     assert.equal(await page.getByText(t.a,{exact:true}).count(),0,t.id)
     assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false,t.id)
     await page.getByText('Provjeri odgovor',{exact:true}).click()
     await page.getByText(t.a,{exact:true}).last().waitFor()
     count++
   }
   if(['h12','h32'].includes(slug)){
     const value=await field.inputValue()
     await page.reload({waitUntil:'domcontentloaded'})
     await page.waitForFunction(v=>document.querySelector('#hrv-odgovor')?.value===v,value)
   }
 }
 assert.equal(count,53)
 assert.deepEqual(errors,[])
 console.log(width,count,'OK')
 await page.close()
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium',args:['--no-sandbox']})
 try{await Promise.all([375,1280].map(w=>verify(b,w)))}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
