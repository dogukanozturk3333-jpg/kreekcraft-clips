const crypto = require('node:crypto');
const jwt = require('jsonwebtoken');
const sodium = require('libsodium-wrappers');
const YAML = require('yaml');

const OWNER = 'dogukanozturk3333-jpg';
const REPO = 'kreekcraft-clips';
const REF = process.env.REPO_REF || 'claude/kreekcraft-gta6-clips-s43raw';

function send(res, status, body) {
  res.statusCode = status;
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  res.end(JSON.stringify(body));
}
function redirect(res, path) {
  res.statusCode = 302;
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('Location', path);
  res.end();
}
function publicBase() {
  const base = process.env.PUBLIC_BASE_URL;
  if (!base || !/^https:\/\//.test(base)) throw new Error('public_base_not_configured');
  return base.replace(/\/$/, '');
}
function cookie(res, value) {
  res.setHeader('Set-Cookie', `connect_oauth_state=${value}; HttpOnly; Secure; SameSite=Lax; Path=/api; Max-Age=600`);
}
function clearCookie(res) {
  res.setHeader('Set-Cookie', 'connect_oauth_state=; HttpOnly; Secure; SameSite=Lax; Path=/api; Max-Age=0');
}
function parseCookies(req) {
  const out = {};
  for (const pair of (req.headers.cookie || '').split(';')) {
    const at = pair.indexOf('=');
    if (at > 0) out[pair.slice(0, at).trim()] = decodeURIComponent(pair.slice(at + 1).trim());
  }
  return out;
}
function signedState(data) {
  const key = process.env.STATE_HMAC_KEY;
  if (!key) throw new Error('state_key_not_configured');
  const raw = Buffer.from(JSON.stringify({...data, nonce: crypto.randomBytes(24).toString('hex'), issued: Date.now()})).toString('base64url');
  const sig = crypto.createHmac('sha256', key).update(raw).digest('base64url');
  return `${raw}.${sig}`;
}
function readState(req, provider) {
  const returned = new URL(req.url, publicBase()).searchParams.get('state');
  const cookieState = parseCookies(req).connect_oauth_state;
  if (!returned || !cookieState || returned !== cookieState) throw new Error('oauth_state_invalid');
  const [raw, sig] = returned.split('.');
  const expected = crypto.createHmac('sha256', process.env.STATE_HMAC_KEY || '').update(raw).digest();
  const actual = Buffer.from(sig || '', 'base64url');
  if (actual.length !== expected.length || !crypto.timingSafeEqual(actual, expected)) throw new Error('oauth_state_invalid');
  const state = JSON.parse(Buffer.from(raw, 'base64url').toString('utf8'));
  if (state.provider !== provider || Date.now() - state.issued > 10 * 60 * 1000) throw new Error('oauth_state_expired');
  return state;
}
async function channelConfig(key) {
  const url = `https://api.github.com/repos/${OWNER}/${REPO}/contents/channels.yml?ref=${encodeURIComponent(REF)}`;
  const r = await fetch(url, {headers:{'Accept':'application/vnd.github+json','User-Agent':'kreekcraft-account-connect'}});
  if (!r.ok) throw new Error('channel_config_unavailable');
  const file = await r.json();
  const config = YAML.parse(Buffer.from(file.content, 'base64').toString('utf8'));
  const channel = config.channels && config.channels[key];
  if (!channel) throw new Error('channel_not_found');
  return {key, channel};
}
async function accounts() {
  const url = `https://api.github.com/repos/${OWNER}/${REPO}/contents/channels.yml?ref=${encodeURIComponent(REF)}`;
  const r = await fetch(url, {headers:{'Accept':'application/vnd.github+json','User-Agent':'kreekcraft-account-connect'}});
  if (!r.ok) throw new Error('channel_config_unavailable');
  const file = await r.json();
  const config = YAML.parse(Buffer.from(file.content, 'base64').toString('utf8'));
  const githubConfigured=Boolean(process.env.GITHUB_APP_ID && process.env.GITHUB_APP_INSTALLATION_ID && process.env.GITHUB_APP_PRIVATE_KEY);
  const baseConfigured=Boolean(process.env.PUBLIC_BASE_URL && process.env.STATE_HMAC_KEY && githubConfigured);
  let names = new Set();
  if (process.env.GITHUB_APP_ID && process.env.GITHUB_APP_INSTALLATION_ID && process.env.GITHUB_APP_PRIVATE_KEY) {
    const token = await installationToken();
    const h = await fetch(`https://api.github.com/repos/${OWNER}/${REPO}/actions/secrets?per_page=100`, {
      headers:{Authorization:`Bearer ${token}`,Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
    });
    if (!h.ok) throw new Error('github_secret_status_unavailable');
    names = new Set((await h.json()).secrets.map(s=>s.name));
  }
  return Object.entries(config.channels || {}).map(([key, c]) => ({
    key, name:c.name || key, youtubeId:c.youtube?.channel_id || '',
    instagramUsername:c.instagram?.username || '',
    youtubeConfigured:!!(baseConfigured && process.env.GOOGLE_CLIENT_ID && process.env.GOOGLE_CLIENT_SECRET && c.youtube?.channel_id),
    instagramConfigured:!!(baseConfigured && process.env.META_APP_ID && process.env.META_APP_SECRET && c.instagram?.username && c.instagram?.login === 'instagram'),
    instagramMode:c.instagram?.login || '',
    secretStatusAvailable:githubConfigured,
    youtubeConnected:!!(c.youtube?.refresh_token_secret && names.has(c.youtube.refresh_token_secret)),
    instagramConnected:!!(c.instagram?.token_secret && c.instagram?.user_id_secret && names.has(c.instagram.token_secret) && names.has(c.instagram.user_id_secret))
  }));
}
function appJwt() {
  const id = process.env.GITHUB_APP_ID;
  const key = (process.env.GITHUB_APP_PRIVATE_KEY || '').replace(/\\n/g, '\n');
  if (!id || !key || !process.env.GITHUB_APP_INSTALLATION_ID) throw new Error('github_app_not_configured');
  const now = Math.floor(Date.now()/1000);
  return jwt.sign({iat:now-30, exp:now+8*60, iss:id}, key, {algorithm:'RS256'});
}
async function installationToken() {
  const token = appJwt();
  const r = await fetch(`https://api.github.com/app/installations/${process.env.GITHUB_APP_INSTALLATION_ID}/access_tokens`, {
    method:'POST', headers:{Authorization:`Bearer ${token}`,Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
  });
  if (!r.ok) throw new Error('github_app_token_failed');
  return (await r.json()).token;
}
async function writeSecret(name, value, token) {
  if (!/^[A-Z][A-Z0-9_]+$/.test(name)) throw new Error('invalid_secret_name');
  const headers={Authorization:`Bearer ${token}`,Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Content-Type':'application/json'};
  const root=`https://api.github.com/repos/${OWNER}/${REPO}/actions/secrets`;
  const keyResponse=await fetch(`${root}/public-key`,{headers});
  if(!keyResponse.ok)throw new Error('github_public_key_failed');
  const publicKey=await keyResponse.json();
  await sodium.ready;
  const key=sodium.from_base64(publicKey.key,sodium.base64_variants.ORIGINAL);
  const encrypted=sodium.crypto_box_seal(Buffer.from(value,'utf8'),key);
  const encryptedValue=sodium.to_base64(encrypted,sodium.base64_variants.ORIGINAL);
  const result=await fetch(`${root}/${encodeURIComponent(name)}`,{method:'PUT',headers,body:JSON.stringify({encrypted_value:encryptedValue,key_id:publicKey.key_id})});
  if(!result.ok)throw new Error('github_secret_write_failed');
}
async function saveYoutubeSecrets(token) {
  await writeSecret('YT_CLIENT_ID',process.env.GOOGLE_CLIENT_ID,token);
  await writeSecret('YT_CLIENT_SECRET',process.env.GOOGLE_CLIENT_SECRET,token);
}
async function saveAppSecrets(token) {
  await writeSecret('GITHUB_APP_ID',process.env.GITHUB_APP_ID,token);
  await writeSecret('GITHUB_APP_INSTALLATION_ID',process.env.GITHUB_APP_INSTALLATION_ID,token);
  await writeSecret('GITHUB_APP_PRIVATE_KEY',process.env.GITHUB_APP_PRIVATE_KEY,token);
}
function callbackUrl(provider) { return `${publicBase()}/api/${provider}/callback`; }
function fail(res, error) {
  clearCookie(res);
  const safe = String(error?.message || 'connection_failed').replace(/[^a-zA-Z0-9_-]/g,'').slice(0,60) || 'connection_failed';
  redirect(res, `/?error=${encodeURIComponent(safe)}`);
}
module.exports={OWNER,REPO,REF,send,redirect,publicBase,cookie,clearCookie,readState,signedState,channelConfig,accounts,installationToken,writeSecret,saveYoutubeSecrets,saveAppSecrets,callbackUrl,fail};
