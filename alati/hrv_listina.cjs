const { chromium }=require('playwright')
const assert=require('node:assert/strict')
;(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for(const width of [375,1280]){
      const page=await b.newPage({viewport:{width,height:830},reducedMotion:'reduce'})
      const errors=[]
      page.on('pageerror',e=>errors.push(e.message))
      await page.goto('http://localhost:'+(process.env.PORT||3355)+'/skripte/hrv/h23',{waitUntil:'domcontentloaded',timeout:90000})
      await page.waitForFunction(()=>typeof window.sw==='function')
      await page.locator('#tab2').click()
      const note=page.locator('#l2 li').filter({hasText:'Povaljska listina'}).first()
      const info=await note.textContent()
      assert.match(info,/1250/)
      assert.match(info,/1184/)
      await page.locator('#tab3').click()
      const row=page.locator('#l3 tr').filter({hasText:'Povaljska listina'}).first()
      await row.waitFor()
      assert.match(await row.innerText(),/1250/)
      for(const i of [4,5,6,7]){
        await page.locator('#tab'+i).click()
        await page.locator('#l'+i).waitFor()
      }
      assert.deepEqual(errors,[])
      console.log(width,'H23 OK')
      await page.close()
    }
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
