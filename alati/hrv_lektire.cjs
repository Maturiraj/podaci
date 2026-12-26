const { chromium } = require('playwright')
const assert = require('node:assert/strict')
async function verify(browser, width, id) {
 const page = await browser.newPage({ viewport: { width, height: 860 }, reducedMotion:'reduce', permissions:['clipboard-read','clipboard-write'] })
 const errors=[]
 page.on('pageerror', e=>errors.push(e.message))
 page.setDefaultTimeout(15000)
 try {
 const response = await page.goto('http://localhost:'+(process.env.PORT || 3352)+'/skripte/hrv/h'+id,{waitUntil:'domcontentloaded',timeout:120000})
 assert.equal(response.status(),200)
 await page.waitForFunction(()=>typeof window.sw==='function')
 for(const tab of [0,1,3,4,6]){
  await page.locator('#tab'+tab).click()
  const panel=page.locator('#l'+tab)
  await panel.waitFor()
  if(tab===4)await page.locator("#pojm-grid2 > *").first().waitFor()
  if(tab===1)assert.match(await panel.textContent(),[/Holofernova smrt/,/Glasnik/i,/Harač/i,/Lovr/i][id-12])
  if(tab===3){
   const grid=page.locator('#cit-grid2 .featured-quote')
   await grid.first().waitFor()
   assert.equal(await grid.count(),40)
   if(id!==12){
    const sample=await grid.first().locator(".fq-text").innerText()
    await grid.first().getByLabel("Kopiraj zapis").click()
    await page.waitForFunction(async prefix=>(await navigator.clipboard.readText()).includes(prefix),sample.trim().slice(0,12))
   }
   if(id===12){
    await page.locator('#cit-search').fill('bičag')
    const visible=page.locator('#cit-grid2 .featured-quote:visible')
    assert.equal(await visible.count(),1)
    await visible.locator('.fq-copy').click()
    await page.waitForFunction(async()=> (await navigator.clipboard.readText()).includes('str. 68'))
    await page.locator('#cit-search').fill('')
    await page.locator('#cit-filters button').filter({hasText:'Holofern'}).click()
    assert.equal(await grid.count(),4)
   }
  }
  await page.waitForFunction(i=>document.getElementById("l"+i).innerText.trim().length>0,tab)
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false,'tab '+tab)
 }
 assert.deepEqual(errors,[])
 assert.equal(await page.evaluate(()=>window.__mtChapterRuntimeErrors?.length||0),0)
 console.log('OK',width,id)
 }catch(e){console.error(width,id,errors,e.message.slice(0,1100));process.exitCode=1}
 finally {await page.close()}
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium', args:['--no-sandbox']})
 try {for(const w of [375,1280])for(const id of [15,14,13,12])await verify(b,w,id)}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
