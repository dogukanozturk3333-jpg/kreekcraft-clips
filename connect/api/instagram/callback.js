const {send,redirect,clearCookie,readState,channelConfig,callbackUrl,installationToken,saveAppSecrets,writeSecret,fail}=require('../../_shared');
async function asJson(r){return r.json().catch(()=>({}));}
module.exports=async function handler(req,res){
  if(req.method!=='GET')return send(res,405,{error:'method_not_allowed'});
  try{
    const url=new URL(req.url,'https://local.invalid');const state=readState(req,'instagram');
    if(url.searchParams.has('error'))throw new Error('instagram_authorization_denied');
    const {channel}=await channelConfig(state.channel);
    const form=new URLSearchParams({client_id:process.env.META_APP_ID,client_secret:process.env.META_APP_SECRET,grant_type:'authorization_code',redirect_uri:callbackUrl('instagram'),code:url.searchParams.get('code')||''});
    const shortResponse=await fetch('https://api.instagram.com/oauth/access_token',{method:'POST',body:form});
    const shortToken=await asJson(shortResponse);if(!shortResponse.ok||!shortToken.access_token)throw new Error('instagram_token_exchange_failed');
    const longUrl=new URL('https://graph.instagram.com/access_token');longUrl.search=new URLSearchParams({grant_type:'ig_exchange_token',client_secret:process.env.META_APP_SECRET,access_token:shortToken.access_token});
    const longResponse=await fetch(longUrl);const longToken=await asJson(longResponse);if(!longResponse.ok||!longToken.access_token)throw new Error('instagram_long_token_exchange_failed');
    const meUrl=new URL('https://graph.instagram.com/me');meUrl.search=new URLSearchParams({fields:'id,username',access_token:longToken.access_token});
    const meResponse=await fetch(meUrl);const me=await asJson(meResponse);
    if(!meResponse.ok||String(me.username||'').toLowerCase()!==state.expected)throw new Error('instagram_identity_mismatch');
    const gh=await installationToken();await saveAppSecrets(gh);
    await writeSecret(channel.instagram.token_secret,longToken.access_token,gh);
    await writeSecret(channel.instagram.user_id_secret,String(me.id),gh);
    clearCookie(res);return redirect(res,`/?connected=Instagram&channel=${encodeURIComponent(channel.name)}`);
  }catch(e){return fail(res,e);}
};
