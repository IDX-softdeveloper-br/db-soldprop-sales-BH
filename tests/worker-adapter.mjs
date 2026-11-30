import {parentPort} from 'node:worker_threads';import {readFile} from 'node:fs/promises';
globalThis.onmessage=null;globalThis.postMessage=(message,transfer=[])=>parentPort.postMessage(message,transfer);
globalThis.fetch=async url=>{try{return new Response(await readFile(new URL(url)),{status:200,headers:{'Content-Type':'application/json'}});}catch{return new Response('Not found',{status:404});}};
parentPort.on('message',data=>globalThis.onmessage?.({data}));await import('../assets/query-worker.js');
