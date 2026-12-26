const { chromium }=require('playwright')
const assert=require('node:assert/strict')
;(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for(const width of [375,1280]){
      const page=await b.newPage({viewport:{width,height:830},reducedMotion:'reduce'})
      const errors=[]
      page.on('pageerror',e=>errors.push(e.message))
      for (const n of [25,26,27,28]) {
        await page.goto('http://localhost:'+(process.env.PORT||3355)+'/skripte/hrv/h'+n,{waitUntil:'domcontentloaded',timeout:90000})
        const prefix=n===25?'prav':'interp'
        await page.waitForFunction(p=>window['_'+p+'State_t0-exercise']?.items.length,prefix)
        const result=await page.evaluate(p=>{
          let total=0, right=0, rounds=0
          const prefix='_'+p+'State_'
          for(const k of Object.keys(window).filter(k=>k.startsWith(prefix))){
            const state=window[k]
            const el=document.getElementById(k.slice(prefix.length))
            if(!el)throw Error(k)
            rounds++
            for(const [i,item] of state.items.entries()){
              const opts=el.querySelectorAll('.prav-opt')
              const button=opts[item.correct]
              if(!button || state.idx!==i)throw Error(k+' '+i)
              if(item.correct===1) right++
              total++
              button.click()
              if(state.score!==i+1 || !button.classList.contains('prav-opt-correct')) throw Error('score '+k)
              if(!el.querySelector('.prav-feedback-body')?.textContent.trim())throw Error('objašnjenje '+k)
              el.querySelector('.prav-feedback button').click()
            }
          }
          return {total,right,rounds}
        },prefix)
        console.log(width,n,result)
        assert.equal(result.rounds,n<27?6:5)
        assert.ok(result.right>0&&result.right<result.total)
      }
      assert.deepEqual(errors,[])
      await page.close()
    }
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
