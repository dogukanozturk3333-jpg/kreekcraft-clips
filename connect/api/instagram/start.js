const {send,redirect,cookie,signedState,channelConfig,callbackUrl}=require('../../_shared');
module.exports=async function handler(req,res){
  if(req.method!=='GET')return send(res,405,{error:'method_not_allowed'});
  try{
    const key=new URL(req.url,'https://local.invalid').searchParams.get('channel');
    const {channel}=await channelConfig(key);const username=channel.instagram?.username;
    if(!username)throw new Error('instagram_username_missing');
    if(channel.instagram?.login!=='instagram')throw new Error('instagram_login_mode_mismatch');
    const state=signedState({provider:'instagram',channel:key,expected:username.toLowerCase()});cookie(res,state);
    const params=new URLSearchParams({client_id:process.env.META_APP_ID,redirect_uri:callbackUrl('instagram'),response_type:'code',scope:'instagram_business_basic,instagram_business_content_publish',state});
    return redirect(res,`https://www.instagram.com/oauth/authorize?${params}`);
  }catch(e){return send(res,400,{error:e.message||'connect_start_failed'});}
};
