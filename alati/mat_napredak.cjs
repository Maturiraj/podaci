// Bundle visa/index.js with esbuild --bundle --platform=node and pass the output file.
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const chapters=require(require('node:path').resolve(process.argv[2])).MAT_VISA_RAZINA.chapters
async function verify(browser,width){
 const page=await browser.newPage({viewport:{width,height:820}})
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 await page.route('**/*',r=>r.request().url()==='http://localhost:4444/'?r.fulfill({contentType:'text/html',body:'<iframe style="width:100%;height:800px" sandbox="allow-scripts allow-same-origin allow-forms allow-popups"></iframe>'}):r.abort())
 await page.goto('http://localhost:4444/')
 for(const [id,html] of Object.entries(chapters)){
  if(!/^p\d\d$/.test(id))continue
  const key='maturiraj_'+id+'_prog'
  await page.evaluate(k=>{localStorage.setItem(k,'99');localStorage.setItem(k+'_ids_v1','["unknown"]')},key)
  async function load(){
   await page.evaluate(s=>new Promise(resolve=>{
    const f=document.querySelector('iframe')
    f.onload=()=>resolve()
    f.srcdoc=s
   }),html)
   return page.frames()[1]
  }
  try{
   let f=await load()
   const pct=()=>f.locator('#prog-pct').textContent({timeout:2000})
   const initial=await pct()
   const total=Number(initial.match(/^0\/(\d+) · 0%$/)?.[1])
   assert(total>0,initial)
   await f.evaluate(()=>{sw(1);sw(2)})
   assert.equal(await pct(),initial)
   const answered=await f.evaluate(()=>{
    const blocks=[...document.querySelectorAll('.qb')].filter(q=>q.querySelector('.qo[onclick^="qa("]'))
    const choose=(q,v)=>[...q.querySelectorAll('.qo')].find(o=>o.getAttribute('onclick').includes(','+v))
    choose(blocks[0],false).click()
    const before=document.querySelector('#prog-pct').textContent
    choose(blocks[1],true).click()
    return [blocks.length,before]
   })
   assert.deepEqual(answered,[total,initial])
   const one='1/'+total+' · '+Math.round(100/total)+'%'
   assert.equal(await pct(),one)
   f=await load()
   assert.equal(await pct(),one)
   await f.evaluate(()=>sw(2))
   await f.evaluate(()=>{
    for(const o of document.querySelectorAll('.qo[onclick^="qa("]'))if(o.getAttribute('onclick').includes(',true'))o.click()
   })
   assert.equal(await pct(),total+'/'+total+' · 100%')
   f=await load()
   assert.equal(await pct(),total+'/'+total+' · 100%')
   assert.equal(await page.evaluate(k=>JSON.parse(localStorage.getItem(k+'_ids_v1')).length,key),total)
   assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),'99')
   const visible=await f.evaluate(()=>{
    const label=document.getElementById('prog-pct')
    if(innerWidth<720)toggleSidebar()
    const wrap=label.parentElement
    return wrap.clientWidth>0 && wrap.scrollWidth<=wrap.clientWidth+1
   })
   assert(visible,'Širina oznake')
   assert.deepEqual(errors,[])
   console.log(width,id,total,'OK')
  }catch(e){console.error(width,id,e.message.slice(0,200),errors.splice(0,4));process.exitCode=1}
 }
 await page.close()
}
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium',args:['--no-sandbox']})
 try{await Promise.all([375,1280].map(w=>verify(b,w)))}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
