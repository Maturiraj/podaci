// Poslužitelj mora biti sastavljen s dopunom za svih šest godišnjih stavki.
const {chromium} = require('playwright')
const assert = require('node:assert/strict')
const essays = require(require('node:path').resolve(process.argv[2]))
const url = 'http://localhost:' + (process.env.PORT || 3337) + '/skripte/hrv/h27'
;(async () => {
  const b = await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for (const width of [375,1280]) {
      const p = await b.newPage({viewport:{width,height:820},reducedMotion:'reduce'})
      const errors = []
      p.on('pageerror', e => errors.push(e.message))
      assert.equal((await p.goto(url,{waitUntil:'domcontentloaded',timeout:90000})).status(),200)
      const group = p.locator('section[aria-label="Ogledni eseji"]')
      await group.waitFor({timeout:30000})
      await p.waitForFunction(()=>typeof window.sw==="function",null,{timeout:15000})
      const cards = group.locator(':scope > div > details')
      assert.equal(await cards.count(),6)
      const seen = new Set()
      for (const card of await cards.all()) {
        const summary = card.locator(':scope > summary')
        await summary.focus()
        await p.keyboard.press('Enter')
        assert.equal(await summary.evaluate(el=>getComputedStyle(el).outlineStyle),'solid')
        const text = card.locator('section[data-primjer]')
        await text.waitFor()
        const name = await text.getAttribute('data-primjer')
        const item = essays[name]
        assert.equal(item.kind,'Esej')
        assert.equal(await text.locator('details[open]').count(),0)
        const expected = [item.prompt,item.paragraphs,...item.checks.map(([,a])=>[a])]
        const parts = await text.locator('details').all()
        assert.equal(parts.length,6)
        for (const [j,part] of parts.entries()) {
          await part.locator('summary').click()
          await part.locator('p').first().waitFor()
          assert.deepEqual(await part.locator('p').allTextContents(),expected[j])
          assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,name)
        }
        seen.add(name)
        await summary.click()
      }
      assert.equal(seen.size,6)
      assert.deepEqual(errors,[])
      console.log(width,[...seen].join(', '),'OK')
      await p.close()
    }
  } finally {await b.close()}
})()
