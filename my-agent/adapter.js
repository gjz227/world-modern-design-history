'use strict';

/* Step 1 only. The caller supplies a semantic classification; no keyword guessing. */
function createAdapter(profile) {
  const rows = new Map(profile.crosswalk.map(row => [row.key, row]));
  const roleSet = new Set([...profile.roles.admissible, ...profile.roles.excluded]);
  const branches = new Set(['uncertain','same','distinct']);
  const owns = (obj, key) => Object.prototype.hasOwnProperty.call(obj, key);
  const clean = input => typeof input === 'string' ? input.trim() : '';

  return function adapt(request) {
    if (!request || typeof request !== 'object' || Array.isArray(request)) throw new TypeError('输入必须是对象');
    const allowed = new Set(['reading_type','role','identity','has_assertion','necessary_endpoint','changes_focus','fields']);
    for (const key of Object.keys(request)) if (!allowed.has(key)) throw new TypeError('第一步只收类型判断，不接收事实或未知输入键：'+key);
    for (const key of ['has_assertion','necessary_endpoint','changes_focus']) {
      if (owns(request,key) && typeof request[key] !== 'boolean') throw new TypeError(key+' 必须是布尔值');
    }
    if (owns(request,'role') && !roleSet.has(request.role)) throw new TypeError('角色不在受控表内');
    if (owns(request,'identity') && !branches.has(request.identity)) throw new TypeError('身份结果须为 uncertain、same 或 distinct');
    if (owns(request,'fields') && (!Array.isArray(request.fields) || request.fields.some(f=>!clean(f)))) throw new TypeError('fields 只收字段名数组');
    const base={stage:1,profile:profile.profile,ku_written:false,relations_written:false};
    const row=rows.get(clean(request.reading_type));
    if (!row) return {...base,status:'needs_type_review',type:null,reason:'未提供有效的阅读类型；不能猜类。'};
    const boundary={reading_type:row.key,rule:row.rule,alternatives:row.alternatives};
    if (profile.roles.excluded.includes(request.role)) return {...base,...boundary,status:'exclude_role',type:null,reason:'该角色不支持建卡。'};
    if (request.has_assertion===false && request.necessary_endpoint===false) return {...base,...boundary,status:'mention_only',type:null,reason:'既无实质陈述，也无不可替代的关系端点。'};
    if (request.changes_focus===true) return {...base,...boundary,status:'review_separate_focus',type:null,reason:'研究对象已换焦点；另行识别，不能自动改类、合并或新建。'};
    if (!row.target) return {...base,...boundary,status:'candidate_pool',type:null,reason:'八类不能无损承接此对象，保留候选。下列替代焦点不是改类指令。'};
    const entry=profile.types[row.target];
    const keys=new Set(entry.fields.map(f=>f.key));
    const field_alignment=(request.fields??[]).map(input=>{
      const key=input.trim();
      const canonical=owns(entry.aliases,key)?entry.aliases[key]:key;
      return {input:key,canonical:keys.has(canonical)?canonical:null,status:keys.has(key)?'known':keys.has(canonical)?'alias':'unmapped'};
    });
    const byTarget=new Map();
    for (const {input,canonical} of field_alignment) if (canonical) {
      if (!byTarget.has(canonical)) byTarget.set(canonical,new Set());
      byTarget.get(canonical).add(input);
    }
    const collisions=[...byTarget].filter(([,names])=>names.size>1).map(([key,names])=>({key,names:[...names]}));
    const knownBasis=request.has_assertion===true || request.necessary_endpoint===true;
    const separate=profile.roles.admissible.includes(request.role) && knownBasis && request.identity==='distinct';
    const status=request.identity==='same'?'existing_identity_review':separate?'type_schema_ready_not_admitted':'type_schema_only';
    return {...base,...boundary,status,type:row.target,folder:'04-knowledge/units/'+entry.folder+'/',
      content_description:entry.subject, boundary_check:entry.boundary,
      subtypes:entry.subtypes, content_fields:entry.fields, field_alignment, collisions,
      metadata:profile.metadata, sections:profile.sections};
  };
}
if (typeof module!=='undefined' && module.exports) module.exports={createAdapter};
