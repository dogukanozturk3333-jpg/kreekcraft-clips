'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {createServer}=require('./server');
const password='test123456';
const headers={Authorization:'Basic '+Buffer.from('admin:'+password).toString('base64')};
async function withServer(env,fn) {
  const server=createServer({env,handlers:{'/api/accounts':'mock','/api/google/start':'mock'},load:()=> (_req,res)=>res.end('mock')});
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  try {await fn('http://127.0.0.1:'+server.address().port);}
  finally {await new Promise(resolve=>server.close(resolve));}
}
test('missing admin secret fails closed; health remains available',async()=>withServer({},async url=>{
  assert.equal((await fetch(url+'/')).status,503);
  assert.equal((await fetch(url+'/health')).status,200);
}));
test('all sensitive routes are protected and correct login works',async()=>withServer({CONNECT_ADMIN_PASSWORD:password},async url=>{
  assert.equal((await fetch(url+'/')).status,401);
  assert.equal((await fetch(url+'/api/accounts')).status,401);
  assert.equal((await fetch(url+'/api/google/start')).status,401);
  assert.equal((await fetch(url+'/',{headers})).status,200);
  assert.equal(await (await fetch(url+'/api/accounts',{headers})).text(),'mock');
  assert.equal((await fetch(url+'/api/google/start',{headers})).status,503);
  assert.equal((await fetch(url+'/api/_shared.js',{headers})).status,404);
}));

test('nine character password is rejected',async()=>withServer({CONNECT_ADMIN_PASSWORD:'123456789'},async url=>{
  assert.equal((await fetch(url+'/')).status,503);
  assert.equal((await fetch(url+'/health')).status,200);
}));
