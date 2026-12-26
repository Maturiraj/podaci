const { chromium } = require('playwright')
const assert = require('node:assert/strict')
;(async () => {
  const b = await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for (const width of [375,1280]) {
      const p = await b.newPage({viewport:{width,height:830}})
      const errors = []
      p.on('pageerror', e => errors.push(e.message))
      p.on('console', e => { if (/same key/i.test(e.text())) errors.push(e.text()) })
      await p.goto('http://localhost:'+(process.env.PORT || 3340)+'/skripte/hrv/h31#HRV-D13-019',{waitUntil:'domcontentloaded',timeout:90000})
      await p.waitForFunction(()=>document.querySelector('label[for="hrv-odgovor"]')?.textContent.includes('tablici T'))
      const rows = p.getByRole('region',{name:'Tablica podataka'}).getByRole('row')
      assert.deepEqual(await rows.evaluateAll(rr=>rr.map(r=>Array.from(r.cells,c=>c.textContent))),[
        ['Mjesec','Prije 18 h','Od 18 h','Ukupno'],['Rujan','80','zatvoreno','80'],['Listopad','80','40','120']
      ])
      assert.deepEqual(errors,[])
      console.log(width,'H31 OK')
      await p.close()
    }
  } finally { await b.close() }
})().catch(err=>{console.error(err);process.exitCode=1})
