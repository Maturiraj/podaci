const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const examples = [['h31','17-018',1],['h31','17-019',0],['h31','17-020',2],['h28/vjezbe','20-006',1],['h27/vjezbe','21-007',0],['h27/vjezbe','21-008',2]]
async function verify(browser,width) {
  const page = await browser.newPage({viewport:{width,height:820},reducedMotion:'reduce'})
  const errors=[]
  page.on('pageerror', e=>errors.push(e.message))
  const open=()=>page.getByRole('button',{name:'Provjeri odgovor',exact:true}).click()
  const region=page.locator('section[aria-labelledby="hrv-primjena"]')
  const buttons=region.getByRole('button')
  const field=page.locator('#hrv-odgovor')
  for(const [path,id,answer] of examples) {
    if (!process.env.S_POVEZNICAMA) await page.goto('about:blank')
    await page.goto('http://localhost:'+(process.env.PORT||3340)+'/skripte/hrv/'+path+'#HRV-'+id,{waitUntil:'domcontentloaded'})
    await field.fill('Provjera '+id)
    const progress=await page.getByRole('progressbar').getAttribute('value')
    await open()
    await region.waitFor()
    assert.equal(await buttons.count(),3)
    for(const i of [(answer+1)%3,(answer+2)%3,answer]){
      await buttons.nth(i).click()
      const feedback=await region.locator('[aria-live]').innerText()
      assert(feedback.startsWith(i===answer?'Točno.':'Pokušaj ponovno.') && feedback.length>65,id)
      assert.equal(await page.getByRole('progressbar').getAttribute('value'),progress)
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    }
    await page.getByRole('button',{name:'Svladano',exact:true}).click()
    await page.reload({waitUntil:'domcontentloaded'})
    await page.locator('#hrv-odgovor:enabled').waitFor()
    assert.equal(await field.inputValue(),'Provjera '+id)
    await open()
    assert.equal(await buttons.nth(answer).getAttribute('aria-pressed'),'true')
    assert.equal(await page.getByRole('button',{name:'Svladano',exact:true}).getAttribute('aria-pressed'),'true')
    console.log(width,id,'OK')
  }
  assert.deepEqual(errors,[])
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium',args:['--no-sandbox']})
 try{await Promise.all([375,1280].map(w=>verify(b,w)))}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
