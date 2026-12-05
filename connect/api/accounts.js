const {send,accounts}=require('./_shared');
module.exports=async function handler(req,res){
  if(req.method!=='GET')return send(res,405,{error:'method_not_allowed'});
  try{return send(res,200,{accounts:await accounts()});}
  catch{return send(res,503,{error:'connection_service_not_ready'});}
};
