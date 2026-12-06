const {send,accounts}=require('./_shared');
function diagnosticCode(error) {
  const code=String(error?.message || '');
  return /^(github_app_not_configured|github_app_private_key_invalid|github_app_token_http_[0-9]{3}|github_secret_status_http_[0-9]{3}|channel_config_local_unavailable)$/.test(code) ? code : 'connection_service_unavailable';
}
async function check() {
  try {
    const result=await accounts();
    console.info('Connection diagnostic: account list OK; YouTube configured='+result.filter(c=>c.youtubeConfigured).length+'; stored YouTube tokens='+result.filter(c=>c.youtubeConnected).length);
    return result;
  } catch(error) {
    console.warn('Connection diagnostic: '+diagnosticCode(error));
    throw error;
  }
}
module.exports=async function handler(req,res){
  if(req.method!=='GET')return send(res,405,{error:'method_not_allowed'});
  try{return send(res,200,{accounts:await check()});}
  catch(error){return send(res,503,{error:diagnosticCode(error)});}
};
module.exports.check=check;
