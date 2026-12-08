const { chromium } = require('playwright');
(async()=>{
 const b=await chromium.launch(); 
 for (const l of ['fr','en','it']){
  const p=await b.newPage();
  await p.goto('file://'+process.cwd()+`/guide-${l}.html`,{waitUntil:'networkidle'});
  await p.evaluate(()=>document.fonts.ready);
  await p.pdf({path:`VIVIA-guide-${l}.pdf`,format:'A4',printBackground:true,preferCSSPageSize:true});
  await p.close();
 }
 await b.close();
})();
