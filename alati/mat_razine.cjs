const assert=require('node:assert/strict')
const { chromium }=require('playwright')
async function run(browser,width){
  const page=await browser.newPage({viewport:{width,height:820},reducedMotion:'reduce'})
  const errors=[]
  page.on('pageerror',err=>errors.push(err.message))
  async function open(level,title,id) {
    await page.goto('http://localhost:'+(process.env.PORT||3340)+'/skripte?sub=mat',{waitUntil:'domcontentloaded',timeout:90000})
    await page.getByText(level+' razina',{exact:true}).first().click()
    await page.getByText(title,{exact:true}).first().click()
    const frame=page.locator('iframe[title="MAT-'+level+' · '+id+'"]')
    await frame.waitFor()
    return frame.contentFrame()
  }
  const chapter=()=>open('A','Složeni maturalni zadaci','p19')
  const frame=await chapter()
  const label=frame.locator('#prog-pct')
  await label.getByText('0/12 · 0%',{exact:true}).or(label.filter({hasText:'0/12 · 0%'})).first().waitFor({state:'attached'})
  await frame.locator('.tab').nth(2).click()
  assert.equal(await label.textContent(),'0/12 · 0%')
  await frame.locator('.qo[onclick*=",true"]').first().click()
  assert.equal(await label.textContent(),'1/12 · 8%')
  const basic=await open('B','Skupovi i brojevi','p01')
  await basic.locator('body').waitFor()
  const again=await chapter()
  await again.locator('#prog-pct').filter({hasText:'1/12 · 8%'}).waitFor({state:'attached'})
  assert.deepEqual(errors,[])
  console.log(width,'OK')
  await page.close()
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium',args:['--no-sandbox']})
 try{await Promise.all([375,1280].map(w=>run(b,w)))}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
