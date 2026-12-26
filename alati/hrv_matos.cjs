const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const base = 'http://localhost:' + (process.env.PORT || 3355) + '/skripte/hrv/'
;(async () => {
  const b = await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for (const width of [375,1280]) {
      const p = await b.newPage({viewport:{width,height:830},reducedMotion:'reduce'})
      const errors = []
      p.on('pageerror', e => errors.push(e.message))
      await p.goto(base+'h29#H29-uvod',{waitUntil:'domcontentloaded',timeout:90000})
      const read = p.getByRole('region',{name:'Čitanje Matoševih novela'})
      await read.waitFor()
      await p.locator('select[aria-label="Odaberi zadatak"]:enabled').waitFor()
      const links = await read.locator('a').evaluateAll(as=>as.map(a=>a.href))
      assert.equal(new Set(links).size,3)
      assert.ok(links.every(url=>url.startsWith('https://www.knjizevnost.hr/')))
      assert.equal(await read.locator('details').count(),3)
      for (const d of await read.locator('details').all()) {
        await d.locator('summary').focus()
        await p.keyboard.press('Enter')
        await d.locator('p').first().waitFor()
        assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      }
      assert.match(await read.innerText(),/naperio/)
      await p.getByText('Provjeri odgovor',{exact:true}).click()
      await p.getByText(/U drugoj Petar telegramom/).first().waitFor()
      await p.goto(base+'h27',{waitUntil:'domcontentloaded',timeout:90000})
      const group = p.locator('section[aria-label="Ogledni eseji"]')
      await group.getByText('Antun Gustav Matoš · Izbor iz novela',{exact:true}).first().click()
      const nav = group.locator('[data-primjer=Matos] nav')
      await nav.waitFor()
      assert.deepEqual(await nav.locator('a').evaluateAll(as=>as.map(a=>a.href)),links)
      assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      assert.deepEqual(errors,[])
      console.log(width,'H29 i H27 OK')
      await p.close()
    }
  } finally { await b.close() }
})().catch(err=>{console.error(err);process.exitCode=1})
