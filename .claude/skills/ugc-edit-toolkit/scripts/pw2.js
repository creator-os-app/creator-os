const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1200,height:2000}});const p=await ctx.newPage();
const urls=new Set();p.on('response',r=>{const u=r.url();if(/file\.notion\.com|notionusercontent/.test(u))urls.add(u)});
await p.goto('https://app.notion.com/p/Blonde-422a607f710b804cb58fc730ec5e1061',{waitUntil:'networkidle',timeout:45000}).catch(e=>console.log('goto',e.message));
for(let i=0;i<15;i++){await p.mouse.wheel(0,1500);await p.waitForTimeout(800);}
await p.waitForTimeout(3000);
const srcs=await p.evaluate(()=>[...document.querySelectorAll('video,video source,img')].map(e=>e.currentSrc||e.src).filter(Boolean));
console.log('dom media',srcs.length);srcs.forEach(s=>console.log(s.slice(0,160)));
console.log('net',urls.size);
fs.writeFileSync('urls.json',JSON.stringify({srcs,net:[...urls]},null,1));
await p.screenshot({path:'notion_full.png',fullPage:true});await b.close();})();
