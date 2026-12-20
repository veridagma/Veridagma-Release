import {readManyBounded,inflate} from './cli.mjs';
import {verifyCurrentRegistry} from './dist/key-trust.js';
import {jsonResult} from './dist/wire.js';
try{const args=process.argv.slice(2);if(args.length!==4)throw Error('Usage: node trust-cli.mjs FILE TRUST REGISTRY ANCHOR');console.log(jsonResult(await verifyCurrentRegistry(...readManyBounded(args),{inflate})));}catch(e){console.error(JSON.stringify({status:'REJECTED',context_verified:false,registry_checked:false,reason:String(e.message??e)}));process.exitCode=1;}
