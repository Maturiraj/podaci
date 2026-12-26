const { chromium }=require('playwright')
const assert=require('node:assert/strict')
;(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for(const width of [375,1280]){
      const page=await b.newPage({viewport:{width,height:830},reducedMotion:'reduce'})
      const errors=[]
      page.on('pageerror',e=>errors.push(e.message))
      for(const num of [11,27,28]){
        await page.goto('http://localhost:'+(process.env.PORT||3355)+'/skripte/hrv/h'+num,{waitUntil:'domcontentloaded',timeout:90000})
        await page.waitForFunction(n=>typeof window.sw==='function'&&document.querySelector(n===11?'#diag-opts':'#d0opts'),num)
        const result=await page.evaluate(n=>{
          const rand=Math.random
          try{
            Math.random=()=>0
            if(n===11){
              window.diagStart()
              const buttons=document.querySelectorAll('#diag-opts .diag-opt')
              const expected=buttons[buttons.length-1]
              expected.click()
              if(!expected.classList.contains('correct'))throw Error('dijagnostika H11')
              window.sw(6)
              window.qzStart()
              const options=document.querySelectorAll('.qz-opt')
              const last=options[options.length-1]
              last.click()
              if(!last.classList.contains('ok'))throw Error('kviz H11')
              return [buttons.length,options.length]
            }
            document.querySelector('[onclick*="diag0Start("]').click()
            const options=document.querySelectorAll('#d0opts .diag-opt')
            options[1].click()
            if(!options[1].classList.contains('correct'))throw Error('dijagnostika H'+n)
            return [options.length]
          }finally{Math.random=rand}
        },num)
        console.log(width,num,result)
      }
      assert.deepEqual(errors,[])
      await page.close()
    }
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
