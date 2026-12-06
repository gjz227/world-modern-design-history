'use strict';
const fs=require('node:fs');
const {createBoundaryAudit}=require('./boundary.js');
try{
  if(process.argv.length!==3)throw new Error('用法：node my-agent/audit-boundaries.cjs <第三步批次.json> 或 -');
  const input=JSON.parse(fs.readFileSync(process.argv[2]==='-'?0:process.argv[2],'utf8'));
  console.log(JSON.stringify(createBoundaryAudit(require('./type-profile.json'))(input),null,2));
}catch(error){
  console.error(error.message);
  process.exitCode=2;
}
