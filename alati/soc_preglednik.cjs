const { chromium } = require('playwright')
const assert = require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']})
 try {
 for(const width of [375,1280]){
  const p=await b.newPage({viewport:{width,height:820},reducedMotion:'reduce'})
  const errors=[]
  p.setDefaultTimeout(12000)
  p.on('pageerror',e=>{errors.push(e.message);console.log('error',e.message)})
  p.on('request',req=>{if(req.frame()!==p.mainFrame() && /fonts\.(googleapis|gstatic)/.test(req.url())) errors.push('Google Fonts')})
  await p.goto('http://localhost:'+(process.env.PORT||3340)+'/skripte?sub=soc',{waitUntil:'domcontentloaded',timeout:90000})
  await p.getByText('Sociološka imaginacija',{exact:true}).first().click({timeout:45000})
  const doc=p.frameLocator('iframe[srcdoc]')
  for(let i=1;i<=12;i++){
   const num=String(i).padStart(2,'0')
   await doc.locator('.sb-item.active').filter({hasText:'S'+num}).waitFor({state:'attached'})
   await doc.locator('body').evaluate(async () => {
    for(let n=0;n<150 && document.fonts.size<8;n++) await new Promise(resolve=>setTimeout(resolve,50))
   })
   const fonts=await doc.locator('body').evaluate(async()=>{
    const loaded=await Promise.all(['Instrument Sans','DM Serif Display'].map(name=>document.fonts.load('16px "'+name+'"','ČćŽšđ')))
    return loaded.map(a=>a.some(f=>f.status==='loaded'))
   })
   assert.deepEqual(fonts,[true,true])
   const tabs=await doc.locator('.tab').all()
   assert.equal(tabs.length,i===1?9:8)
   for(let j=0;j<tabs.length;j++){
    const tab=tabs[j]
    await tab.evaluate(el=>el.click())
    await doc.locator('#l'+j+'.on').waitFor()
    if(j===6) assert.ok(await doc.locator('#quiz-container').evaluate(e=>e.childElementCount>0))
    const delta=await doc.locator('html').evaluate(x=>x.scrollWidth-x.clientWidth)
    if(delta>1)errors.push([num,await tab.innerText(),delta])
   }
   console.log(width,num,tabs.length,fonts)
   if(i===2) {
    await doc.locator('.cp-item').first().evaluate(e=>e.click())
    await p.waitForFunction(()=>JSON.parse(localStorage.getItem('soc_s02_cp')||'[]')[0])
   }
   if(i<12)await doc.locator('.sb-item').nth(i).evaluate(e=>e.click())
  }
  await doc.getByText('Pojmovnik u S01 →',{exact:true}).click()
  await doc.locator('#l8.on #pojm-search').fill('tranzicija')
  assert.ok(await doc.locator('.pojm:visible').count()>0)
  assert.ok(await doc.locator('.pojm:visible').count()<70)
  console.log(errors)
  assert.deepEqual(errors,[])
  await p.close()
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
