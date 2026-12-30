// node tools/regression399.cjs [--watch] [--quick] [--html=文件] [--before=Git提交] [方案.json ...]
// Node 20+ 与 Playwright。离线运行可指定 CHROME_PATH 为系统 Chrome 可执行文件。
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {execFile,execFileSync}=require('node:child_process');
const args=process.argv.slice(2), root=path.resolve(__dirname,'..');
const value=(key,fallback)=>args.find(x=>x.startsWith(key+'='))?.slice(key.length+1)||fallback;
const html=path.resolve(value('--html',path.join(root,'index.html')));
const configs=args.filter(x=>!x.startsWith('--')).map(x=>path.resolve(x));
const jobs=Math.max(1,Math.min(4,Number(value('--jobs',3))||1));
const quick=args.includes('--quick');
async function run(){
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'hsr-axis-')),files=[];
 let failed=0;
 try{
  function history(rev){
   if(!/^[a-f0-9]{7,40}$/.test(rev))throw Error('对照版本必须是 Git 提交号');
   const file=path.join(tmp,rev+'.html');files.push(file);
   fs.writeFileSync(file,execFileSync('git',['show',rev+':index.html'],{cwd:root,maxBuffer:64000000}));
   return file;
  }
  const snapshots=quick?[]:['df8e7663ce3623f1a57a4ec65869e347b4d9f74b','fbea8702315ded73d3f42964172051f636037960',value('--before','a97862732ab4ded82507dabfcc9e6e1c942de680')].map(history);
  const tests=fs.readdirSync(__dirname).filter(n=>/^axis3\d\d\w*\.js$/.test(n)&&(!quick||n.startsWith("axis399"))).sort();
  if(!tests.length)throw Error('未找到回归测试');
  const total=tests.length;
  const worker=async()=>{
   while(tests.length){
    const file=tests.shift();
    const cmd=['tools/'+file,html];
    if(process.env.CHROME_PATH)cmd.unshift('-r','./tools/browser399.cjs');
    if(file==='axis354.js')cmd.splice(cmd.length-1,1,snapshots[0],html,snapshots[2]);
    if(file==='axis394.js')cmd.push(snapshots[1],...configs);
    await new Promise(resolve=>execFile(process.execPath,cmd,{cwd:root,windowsHide:true,timeout:180000,maxBuffer:8000000},(err,out,stderr)=>{
     if(err)failed++;
     const tail=out.trim().split(/\r?\n/).at(-1)?.slice(-135);
     console.log((err?'FAIL ':'PASS ')+file+' '+(tail||''));
     if(err) console.error((stderr||err.message).split(/\r?\n/).filter(s=>s.length<1500).slice(-20).join('\n'));
     resolve();
    }));
   }
  };
  await Promise.all(Array.from({length:jobs},worker));
  console.log(`通过 ${total-failed}/${total}，失败 ${failed}${quick?"（本版专项）":""}`);
  return failed?1:0;
 }finally{
  for(const f of files)if(fs.existsSync(f))fs.unlinkSync(f);
  fs.rmdirSync(tmp);
 }
}
let busy=false,pending=false;
async function request(){
 if(busy){pending=true;return;}
 busy=true;
 try{do{pending=false;process.exitCode=await run();}while(pending);}
 catch(err){process.exitCode=1;console.error(err.message);}
 finally{busy=false;}
}
if(args.includes('--watch')){
 let timer;
 const again=()=>{clearTimeout(timer);timer=setTimeout(request,550);};
 fs.watch(path.dirname(html),(_,n)=>{if(n===path.basename(html))again()});
 fs.watch(__dirname,(_,n)=>{if(/^axis3\d\d\w*\.js$/.test(n))again()});
}
request();
