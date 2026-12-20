import {readFileSync} from 'node:fs';
import {parse,canonical,encode} from '../typescript/dist/wire.js';
import {verifyReport} from '../typescript/dist/verifier.js';
import {inflate} from '../typescript/cli.mjs';
import {browserInflate} from '../typescript/dist/browser-inflate.js';
const bytes=s=>Buffer.from(s,'base64');
async function attempt(fn){try{return await fn();}catch{return null;}}
for(const line of readFileSync(0,'utf8').trim().split('\n')){
 const c=JSON.parse(line);let result;
 if(c.kind==='json')result=await attempt(()=>canonical(parse(bytes(c.raw))));
 else{
  const run=fn=>attempt(async()=>{
   if(c.kind==='report')return canonical((await verifyReport(encode(c.policy),encode(c.report),fn)).summary);
   const raw=bytes(c.raw);if(raw[0]!==0x78)throw Error('Outside profile');
   return Buffer.from(await fn(raw,c.size)).toString('base64');
  });
  result=await run(inflate);const web=await run(browserInflate);
  if(result!==web)throw Error('Node/browser disagreement '+c.id);
 }
 console.log(JSON.stringify({id:c.id,result}));
}
