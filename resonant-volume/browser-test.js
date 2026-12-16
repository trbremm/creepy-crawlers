const {spawn}=require('node:child_process')
const fs=require('node:fs'),path=require('node:path')
const profile=path.resolve('work','run-'+Date.now())
const target=process.argv.includes('--boundaries')?'outputs/Boundaries.html':'index.html'
const edge=spawn(process.argv.slice(2).find(arg=>arg!=='--boundaries')||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
 ['--headless','--disable-gpu','--disable-background-networking','--no-first-run','--remote-debugging-port=0','--user-data-dir='+profile,require('url').pathToFileURL(target).href+'#test'],{stdio:'ignore'})
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
async function test(){
  const file=path.join(profile,'DevToolsActivePort')
  for(let i=0;i<100&&!fs.existsSync(file);i++)await sleep(100)
  const port=parseInt(fs.readFileSync(file,'utf8'))
  const url='http://127.0.0.1:'+port+'/json/list'
  for(let i=0;i<40;i++){
    const tabs=await (await fetch(url)).json()
    const page=tabs.find(p=>p.url.endsWith(target+'#test'))
    if(page?.title==='PANEL PASS'){console.log(page.title);return}
    if(i===39)throw Error(page?.title||'No test tab')
    await sleep(250)
  }
}
test().finally(()=>edge.kill())
