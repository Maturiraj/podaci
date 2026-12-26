// Pokreni protiv lokalnog integracijskog poslužitelja uz instaliran Playwright i Chromium.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const chapters = process.argv[2] ? require(require('node:path').resolve(process.argv[2])) : require('../../skripte/app/skripte/data/hrv-components/vjezbe2027.json')
const hints = Object.values(chapters).flatMap(c=>c.tasks).filter(t=>t.hint).length
assert.ok([65,105,153].includes(hints))
const base = 'http://localhost:' + (process.env.PORT || 3336) + '/skripte/hrv/'

async function verify(browser, width, group) {
  const page = await browser.newPage({ viewport: { width, height: 830 }, reducedMotion: 'reduce' })
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  const selector = page.getByLabel('Odaberi zadatak')
  const field = page.locator('#hrv-odgovor')
  const ids = new Set()
  let requirements = 0
  for (const [slug, chapter] of Object.entries(chapters)) {
    if (Number(slug.slice(1))%2 !== group) continue
    const url = base + slug + (Number(slug.slice(1)) <= 28 ? '/vjezbe' : '')
    const response = await page.goto(url, {waitUntil:'domcontentloaded', timeout:90000})
    assert.equal(response.status(), 200, slug)
    await page.locator('select[aria-label="Odaberi zadatak"]:enabled').waitFor()
    for (const [i,t] of chapter.tasks.entries()) {
      if (process.env.SAMO_ISHODI && !t.hint) continue
      await selector.selectOption(String(i))
      assert.equal(await page.locator('label[for="hrv-odgovor"]').textContent(), t.q, t.id)
      if (t.text != null) {
        const source = chapter.texts[t.text]
        if (source.includes('|')) await page.locator('article table').waitFor()
        else assert.equal(await page.locator('article p').first().textContent(), source, t.id)
      }
      if (t.hint) {
        await page.locator('article summary').click()
        await page.getByText(t.hint,{exact:true}).waitFor()
        requirements++
      }
      await field.fill('Provjera ' + t.id)
      await page.getByRole('button',{name:'Provjeri odgovor',exact:true}).click()
      await page.getByText(t.a,{exact:true}).last().waitFor()
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,t.id)
      ids.add(t.id)
    }
    const last = await field.inputValue()
    if (last && /h(19|27|28|29|30|31|32)$/.test(slug)) {
      await page.reload({waitUntil:'domcontentloaded'})
      await page.locator('#hrv-odgovor:enabled').waitFor()
      assert.equal(await field.inputValue(), last, slug)
    }
    console.log(width, slug, ids.size, requirements)
  }
  assert.deepEqual(errors,[])
  await page.close()
  return [ids.size,requirements]
}
;(async()=>{
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try {
    await Promise.all([375,1280].map(async w=>{
      const [a,b] = await Promise.all([0,1].map(g=>verify(browser,w,g)))
      assert.equal(a[0]+b[0],process.env.SAMO_ISHODI ? hints : 206)
      assert.equal(a[1]+b[1],hints)
      console.log('OK',w,a[0]+b[0],a[1]+b[1])
    }))
  }
  finally { await browser.close() }
})()
