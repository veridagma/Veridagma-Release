import {readFileSync} from 'node:fs';
import {verifyCurrentRegistry} from '../typescript/dist/key-trust.js';
import {encode,parse,canonical} from '../typescript/dist/wire.js';
import {inflate} from '../typescript/cli.mjs';
const cases=parse(readFileSync(process.argv[2]));const results=[];
for(const c of cases){try{const r=await verifyCurrentRegistry(...[c.cert,c.pins,c.registry,c.anchor].map(x=>encode(canonical(x))),{now:c.now,inflate});results.push({name:c.name,accepted:true,status:r.status,hash:r.registry_sha256,sequence:String(r.registry_sequence)});}catch(e){results.push({name:c.name,accepted:false,reason:String(e.message??e)});}}
console.log(JSON.stringify(results));
