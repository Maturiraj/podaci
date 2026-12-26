const assert = require('node:assert/strict')
const { chromium } = require('playwright')
const path = require('node:path')
const url = 'http://localhost:' + (process.env.PORT || 3338) + '/skripte?sub=psi'
;(async () => {
  const {psychologyModules} = await import(path.resolve(process.argv[2]))
  const cases=['nacrt-istrazivanja','osobine-i-ispitivanje-licnosti','stavovi-i-predrasude','grupa-i-socijalni-utjecaj','operantno-i-socijalno-ucenje','pojam-i-mjerenje-inteligencije'].map(slug=>{
    const mod=psychologyModules.find(m=>m._chapters.some(c=>c.slug===slug))
    return [mod,mod._chapters.find(c=>c.slug===slug)]
  })
  assert.equal(psychologyModules.filter(m => m._chapters?.length).length,10)
  const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for(const width of [375,1280]){
      const p=await b.newPage({viewport:{width,height:820},reducedMotion:'reduce'})
      const errors=[]
      p.on('pageerror',e=>errors.push(e.message))
      for(const [mod,ch] of cases) {
        assert.equal((await p.goto(url,{waitUntil:'domcontentloaded',timeout:90000})).status(),200)
        await p.getByText(mod.title,{exact:true}).click()
        await p.getByText(ch.title,{exact:true}).click()
        if(ch.slug.startsWith('pojam-')) await p.getByText(/prilagodbeno ponašanje/).first().waitFor()
        else if(ch.slug.startsWith('operantno')) await p.getByText('Kako odrediti posljedicu ponašanja?',{exact:false}).first().waitFor()
        for(const t of ch.tasks){
          await p.getByText(t.q,{exact:true}).click()
          await p.getByText('✓ Odgovor: '+t.answer,{exact:true}).waitFor()
        }
        for(const q of ch.quiz) {
          const box=p.getByText(q.q,{exact:false}).last().locator('..')
          await box.getByRole('button').nth(q.answer).click()
        }
        await p.getByRole('button',{name:/Provjeri odgovore/}).click()
        for(const q of ch.quiz) await p.getByText(q.exp,{exact:false}).last().waitFor()
        const overflow=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
        console.log(width,ch.slug,ch.tasks.length,ch.quiz.length,'višak px',overflow)
        assert.ok(overflow<=0)
      }
      assert.deepEqual(errors,[])
      await p.close()
    }
  } finally {await b.close()}
})()
