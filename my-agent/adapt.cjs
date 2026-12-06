'use strict';
const fs=require('node:fs');
const {createAdapter}=require('./adapter.js');
const profile=require('./type-profile.json');
const arg=process.argv[2];
try {
  if (process.argv.length!==3) throw new Error('用法：node my-agent/adapt.cjs --profile | 类型代码 | -（stdin JSON）| 请求文件.json');
  const input=arg==='-'?JSON.parse(fs.readFileSync(0,'utf8')):
    arg.endsWith('.json')?JSON.parse(fs.readFileSync(arg,'utf8')):{reading_type:arg};
  const result=arg==='--profile'?profile:createAdapter(profile)(input);
  console.log(JSON.stringify(result,null,2));
} catch(error) {
  console.error(error.message);
  process.exitCode=2;
}
