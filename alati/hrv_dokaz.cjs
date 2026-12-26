const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const ids=['17-001','17-004','17-005','17-014','17-016','17-017','18-001']
async function verify(browser,width) {
  const page=await browser.newPage({viewport:{width,height:820},reducedMotion:'reduce'})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  let total=0
  for (const id of ids){
    const path=id==='18-001'?'h03/vjezbe':'h31'
    await page.goto('about:blank')
    await page.goto('http://localhost:'+(process.env.PORT||3340)+'/skripte/hrv/'+path+'#HRV-'+id,{waitUntil:'domcontentloaded'})
    const main=page.locator('#hrv-odgovor:enabled')
    await main.fill('Glavni '+id)
    const progress=page.getByRole('progressbar')
    const before=await progress.getAttribute('value')
    const cards=page.locator('[aria-label="Dodatna primjena"] details')
    await cards.first().waitFor()
    const n=await cards.count()
    assert.equal(n,id==='17-016'?4:1)
    for (let i=0;i<n;i++){
      const c=cards.nth(i)
      await c.locator('summary').click()
      await c.locator('textarea').fill(id+'-'+i)
      await c.getByRole('button').click()
      assert((await c.locator('div p').innerText()).length>80)
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      await c.locator('textarea').fill('Drugi '+id+'-'+i)
      assert.equal(await c.getByRole('button').getAttribute('aria-expanded'),'false')
      total++
    }
    await page.reload({waitUntil:'domcontentloaded'})
    await cards.first().waitFor()
    await main.waitFor()
    assert.equal(await main.inputValue(),'Glavni '+id)
    assert.equal(await progress.getAttribute('value'),before)
    for(let i=0;i<n;i++) {
      const c=cards.nth(i)
      if(!await c.evaluate(d=>d.open)) await c.locator('summary').click()
      assert.equal(await c.locator('textarea:enabled').inputValue(),'Drugi '+id+'-'+i)
    }
  }
  assert.deepEqual(errors,[])
  assert.equal(total,10)
  console.log(width,total,'vježbi, objašnjenja i spremljenih unosa')
  await page.close()
}
;(async()=>{
  const b=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox']})
  try { for(const w of [375,1280]) await verify(b,w) } finally {await b.close()}
})()
