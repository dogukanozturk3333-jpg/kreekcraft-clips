const {send,redirect,clearCookie,readState,channelConfig,callbackUrl,installationToken,saveYoutubeSecrets,saveAppSecrets,writeSecret,fail}=require('../../_shared');
async function body(r){return r.json().catch(()=>({}));}
module.exports=async function handler(req,res){
  if(req.method!=='GET')return send(res,405,{error:'method_not_allowed'});
  try{
    const url=new URL(req.url,'https://local.invalid');
    const state=readState(req,'google');
    if(url.searchParams.has('error'))throw new Error('google_authorization_denied');
    const {channel}=await channelConfig(state.channel);
    const form=new URLSearchParams({code:url.searchParams.get('code')||'',client_id:process.env.GOOGLE_CLIENT_ID,client_secret:process.env.GOOGLE_CLIENT_SECRET,redirect_uri:callbackUrl('google'),grant_type:'authorization_code'});
    const exchange=await fetch('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:form});
    const tokens=await body(exchange);if(!exchange.ok||!tokens.access_token)throw new Error('google_token_exchange_failed');
    if(!tokens.refresh_token)throw new Error('google_refresh_token_missing_reconnect_with_consent');
    const identity=await fetch('https://www.googleapis.com/youtube/v3/channels?part=id%2Csnippet&mine=true',{headers:{Authorization:`Bearer ${tokens.access_token}`}});
    const channels=await body(identity);if(!identity.ok)throw new Error('youtube_identity_check_failed');
    const match=(channels.items||[]).find(c=>c.id===state.expected);
    if(!match)throw new Error('youtube_channel_mismatch');
    const gh=await installationToken();await saveAppSecrets(gh);await saveYoutubeSecrets(gh);await writeSecret(channel.youtube.refresh_token_secret,tokens.refresh_token,gh);
    clearCookie(res);return redirect(res,`/?connected=YouTube&channel=${encodeURIComponent(channel.name)}`);
  }catch(e){return fail(res,e);}
};
