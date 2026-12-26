const { chromium }=require('playwright')
const assert=require('node:assert/strict')
;(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for(const width of [375,1280]){
      const page=await b.newPage({viewport:{width,height:830},reducedMotion:'reduce'})
      const errors=[]
      page.on('pageerror',e=>errors.push(e.message))
      await page.goto('http://localhost:'+(process.env.PORT||3355)+'/skripte/hrv/h18',{waitUntil:'domcontentloaded',timeout:90000})
      await page.waitForFunction(()=>typeof window.scannerGo==='function')
      await page.evaluate(()=>window.sw(5))
      const input=page.locator('#scanner-in')
      const result=page.locator('#scanner-out')
      const scan=page.locator('[onclick="scannerGo()"]')
      await input.fill('crvena\nradio')
      await scan.click()
      assert.deepEqual(await result.locator('tbody tr td:last-child').allTextContents(),['3','3'])
      await input.fill('grad\nmore\nmlad\ngore\nglad\nzore\ndan\nsan')
      await scan.click()
      assert.match(await result.innerText(),/ABABABCC/)
      await page.locator('[onclick="scannerDemo()"]').first().click()
      assert.match(await input.inputValue(),/Smaknu Ture/)
      assert.deepEqual(await result.locator('tbody tr td:last-child').allTextContents(),['10','10','10'])
      await page.locator('[onclick="scannerClear()"]').first().click()
      assert.equal(await input.inputValue(),'')
      assert.deepEqual(errors,[])
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      console.log(width,'H18 OK')
      await page.close()
    }
  } finally {await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
