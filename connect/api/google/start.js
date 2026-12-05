const {send,redirect,cookie,signedState,channelConfig,callbackUrl}=require('../../api/_shared');
module.exports=async function handler(req,res){
  if(req.method!=='GET')return send(res,405,{error:'method_not_allowed'});
  try{
    const key=new URL(req.url,'https://local.invalid').searchParams.get('channel');
    const {channel}=await channelConfig(key);
    const expected=channel.youtube?.channel_id;
    if(!expected)throw new Error('youtube_channel_id_missing');
    const state=signedState({provider:'google',channel:key,expected});cookie(res,state);
    const params=new URLSearchParams({client_id:process.env.GOOGLE_CLIENT_ID,redirect_uri:callbackUrl('google'),response_type:'code',scope:'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly',access_type:'offline',prompt:'consent select_account',include_granted_scopes:'true',state});
    return redirect(res,`https://accounts.google.com/o/oauth2/v2/auth?${params}`);
  }catch(e){return send(res,400,{error:e.message||'connect_start_failed'});}
};
