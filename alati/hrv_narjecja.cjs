const { chromium }=require('playwright')
const assert=require('node:assert/strict')
const src=require('node:fs').readFileSync(process.argv[2],'utf8')
const items=JSON.parse(src.split('const IP_PRIMJERI = ')[1].split('];')[0]+']')
;(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for(const width of [375,1280]){
      const page=await b.newPage({viewport:{width,height:830},reducedMotion:'reduce'})
      const errors=[]
      page.on('pageerror',e=>errors.push(e.message))
      await page.goto('http://localhost:'+(process.env.PORT||3355)+'/skripte/hrv/h24',{waitUntil:'domcontentloaded',timeout:90000})
      await page.waitForFunction(()=>typeof window.ipAnswer==='function')
      await page.locator('#tab5').click()
      await page.locator('#ip-exercise .rc-opt').first().waitFor()
      const seen=new Set()
      for(let i=0;i<25;i++){
        const quiz=page.locator('#ip-exercise')
        const text=await quiz.locator('.rc-sentence strong').textContent()
        const key=items.find(item=>item.name===text).key
        seen.add(text)
        assert.deepEqual(await quiz.locator('.rc-opt-label').allTextContents(),['Kajkavski','Čakavski','Štokavski'])
        await quiz.locator('[data-key="'+key+'"]').click()
        assert.match(await quiz.locator('.rc-fb-head').innerText(),/Točno!/)
        assert.ok((await quiz.locator('.rc-fb-exp').textContent()).length>25)
        assert.ok(await quiz.evaluate(el=>el.scrollWidth<=el.clientWidth+1))
        await quiz.locator('.rc-fb-actions button').click()
      }
      assert.equal(seen.size,25)
      assert.match(await page.locator('#ip-result').innerText(),/25 \/ 25/)
      await page.locator('#ip-result button').first().click()
      assert.match(await page.locator('#ip-exercise .rc-score').innerText(),/0 \/ 0/)
      assert.deepEqual(errors,[])
      console.log(width,seen.size,'OK')
      await page.close()
    }
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
