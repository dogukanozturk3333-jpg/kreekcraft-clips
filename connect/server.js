'use strict';
const http = require('node:http');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const routes = {
  '/api/accounts': './api/accounts',
  '/api/google/start': './api/google/start',
  '/api/google/callback': './api/google/callback',
  '/api/instagram/start': './api/instagram/start',
  '/api/instagram/callback': './api/instagram/callback'
};
function equal(a,b) {
  return crypto.timingSafeEqual(crypto.createHash('sha256').update(a).digest(), crypto.createHash('sha256').update(b).digest());
}
function authorized(header, password) {
  if (typeof password !== 'string' || password.length < 10 || typeof header !== 'string' || !header.startsWith('Basic ')) return false;
  const supplied = Buffer.from(header.slice(6), 'base64').toString('utf8');
  return equal(supplied, 'admin:' + password);
}
function createServer({env = process.env, handlers = routes, load = require} = {}) {
  return http.createServer(async (req,res) => {
    res.setHeader('Cache-Control','no-store');
    res.setHeader('X-Content-Type-Options','nosniff');
    res.setHeader('X-Frame-Options','DENY');
    res.setHeader('Referrer-Policy','no-referrer');
    const send = (status, body, type='text/plain; charset=utf-8') => {
      res.writeHead(status, {'Content-Type':type}); res.end(body);
    };
    try {
      const url = new URL(req.url,'http://localhost');
      if(url.pathname === '/health') return send(200,'ok');
      if (!env.CONNECT_ADMIN_PASSWORD || env.CONNECT_ADMIN_PASSWORD.length < 10)
        return send(503,'Administrator access is not configured.');
      if (!authorized(req.headers.authorization,env.CONNECT_ADMIN_PASSWORD)) {
        res.setHeader('WWW-Authenticate','Basic realm="Channel Connect", charset="UTF-8"');
        return send(401,'Authentication required.');
      }
      if (req.method !== 'GET') return send(405,'Method not allowed.');
      if (url.pathname === '/') return send(200,fs.readFileSync(path.join(__dirname,'index.html')),'text/html; charset=utf-8');
      if (!Object.hasOwn(handlers,url.pathname)) return send(404,'Not found.');
      if (url.pathname.startsWith('/api/google/') || url.pathname.startsWith('/api/instagram/')) {
        const provider = url.pathname.split('/')[2];
        const required = ['PUBLIC_BASE_URL','STATE_HMAC_KEY','GITHUB_APP_ID','GITHUB_APP_INSTALLATION_ID','GITHUB_APP_PRIVATE_KEY', ...(provider==='google'?['GOOGLE_CLIENT_ID','GOOGLE_CLIENT_SECRET']:['META_APP_ID','META_APP_SECRET'])];
        if (required.some(k=>!env[k])) return send(503,'Provider setup is incomplete.');
      }
      return await load(handlers[url.pathname])(req,res);
    } catch {
      if(!res.headersSent) send(500,'Connection service error.');
      else res.end();
    }
  });
}
if(require.main===module) {
  if(!process.env.PUBLIC_BASE_URL && process.env.RENDER_EXTERNAL_URL) process.env.PUBLIC_BASE_URL=process.env.RENDER_EXTERNAL_URL;
  createServer().listen(Number(process.env.PORT || 3000),'0.0.0.0',()=>{
    require('./api/accounts').check().catch(()=>{});
  });
}
module.exports={createServer,authorized};
