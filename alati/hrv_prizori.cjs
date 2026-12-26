const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const chapters = require(require('node:path').resolve(process.argv[2]))
const base = 'http://localhost:' + (process.env.PORT || 3355) + '/skripte/hrv/'
async function test(browser,width) {
  const page = await browser.newPage({viewport:{width,height:830},reducedMotion:'reduce'})
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  const ids = new Set()
  for (const [slug, chapter] of Object.entries(chapters)) {
    const tasks=chapter.tasks.filter(t=>chapter.texts[t.text]?.includes('Uputa za čitanje u vlastitom izdanju'))
    if(!tasks.length)continue
    const path=base+slug+(Number(slug.slice(1))<=28?'/vjezbe':'')
    await page.goto(path+'#'+tasks[0].id,{waitUntil:'domcontentloaded',timeout:90000})
    const chooser=page.getByRole('combobox',{name:'Odaberi zadatak'})
    await chooser.waitFor()
    await page.locator('#hrv-odgovor:enabled').waitFor()
    for(const t of tasks) {
      await chooser.selectOption(String(chapter.tasks.indexOf(t)))
      await page.getByText(chapter.texts[t.text],{exact:true}).waitFor()
      await page.getByText('Provjeri odgovor',{exact:true}).click()
      await page.getByText(t.a,{exact:true}).last().waitFor()
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      ids.add(t.id)
    }
  }
  assert.equal(ids.size,42)
  assert.deepEqual(errors,[])
  console.log(width,ids.size,'OK')
  await page.close()
}
;(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium', args:['--no-sandbox']})
  try { await Promise.all([375,1280].map(w=>test(b,w))) } finally { await b.close() }
})().catch(err=>{console.error(err);process.exitCode=1})
