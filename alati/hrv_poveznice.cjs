// PORT=3340 node alati/hrv_poveznice.cjs put/do/vjezbe2027.json
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const chapters = require(require('node:path').resolve(process.argv[2]))
const base = 'http://localhost:' + (process.env.PORT || 3340) + '/skripte/hrv/'
async function verify(browser, width) {
  const page = await browser.newPage({viewport:{width,height:830}, reducedMotion:'reduce'})
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  const field = page.locator('#hrv-odgovor')
  const ids = new Set()
  for (const [slug, chapter] of Object.entries(chapters)) {
    const url = base + slug + (Number(slug.slice(1)) <= 28 ? '/vjezbe' : '') + '#'
    for (const t of chapter.tasks) {
      await page.goto(url+t.id, {waitUntil:'domcontentloaded',timeout:90000})
      await page.locator('select[aria-label="Odaberi zadatak"]:enabled').waitFor()
      await page.waitForFunction(q=>document.querySelector('label[for="hrv-odgovor"]')?.textContent===q,t.q,{timeout:6000})
      assert.equal(await field.inputValue(),'',t.id)
      assert.equal(await page.getByText('Sakrij objašnjenje',{exact:true}).count(),0,t.id)
      await field.fill('Nacrt '+t.id)
      await page.getByText('Provjeri odgovor',{exact:true}).click()
      await page.getByText(t.a,{exact:true}).last().waitFor()
      ids.add(t.id)
    }
    if(chapter.tasks.length>1){
      await page.goBack()
      const prev=chapter.tasks.at(-2)
      await page.waitForFunction(id=>document.querySelector('#hrv-odgovor')?.value==='Nacrt '+id,prev.id)
      await page.goForward()
      await page.waitForFunction(id=>document.querySelector('#hrv-odgovor')?.value==='Nacrt '+id,chapter.tasks.at(-1).id)
    }
  }
  assert.equal(ids.size,206)
  assert.deepEqual(errors,[])
  console.log('OK',width,ids.size)
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium',args:['--no-sandbox']})
 try{await Promise.all([375,1280].map(w=>verify(b,w)))}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
