'use strict';

// Consume decisions made by a reader after Step 3. This review never changes the taxonomy.
function createBoundaryAudit(profile) {
  const adapt=createAdapterForAudit(profile);
  const types=new Set(Object.keys(profile.types));
  const pool=new Set(profile.crosswalk.filter(r=>!r.target).map(r=>r.key));
  const validFocus=new Set(profile.crosswalk.map(r=>r.key));
  const str=(x)=>typeof x==='string'?x.trim():'';
  const normalize=s=>str(s).normalize('NFKC').toLowerCase().replace(/\s+/g,' ');
  return function audit(input) {
    if (!input || input.stage!==3 || !Array.isArray(input.records)) throw new TypeError('输入须为第 3 步判断批次：{stage:3, records:[…]}');
    const cases=[], groups=new Map(), names=new Map(), poolGroups=new Map(), ids=new Set();
    const collect=(index,key,row)=>{if(!index.has(key))index.set(key,[]);index.get(key).push(row);};
    const issues=[];
    const flag=(code,refs,note)=>issues.push({code,records:refs.map(c=>c.id),note});
    for (const record of input.records) {
      if (!record || typeof record!=='object' || Array.isArray(record)) throw new TypeError('判断记录须为对象');
      const id=str(record.id);
      if (!id || ids.has(id)) throw new TypeError('每条记录都需不重复的 id');
      ids.add(id);
      const identity=str(record.identity_key);
      const prior=str(record.proposed_type);
      const reading=str(record.decision?.reading_type);
      const r=adapt(record.decision??{});
      const source=record.source??{};
      const chapter=str(source.chapter_id);
      const file=str(source.source_file);
      const anchor=str(source.figure_or_span);
      const valid=/^(0[1-9]|[12][0-9]|3[0-7])$/.test(chapter) &&
        str(source.doc_id)==='wdh-'+chapter && file==='02-sources/original-markdown/chapter-'+chapter+'.md' &&
        Number.isInteger(source.physical_page) && source.physical_page>0 && !!anchor;
      const locator=valid?file+'#pdf-p-'+source.physical_page+' · '+anchor:null;
      const c={id,reading_type:reading||null,existing_proposal:prior||null,recommended_type:r.type,
        adaptation_status:r.status,locator,identity_key:identity||null};
      cases.push(c);
      if (!valid) flag('source_locator_gap',[c],'缺少真实来源格式或明确页／图／段定位；不纳入发现线索。格式正确也不证明证据内容。');
      if (!identity || record.decision?.identity==='uncertain') flag('identity_needs_review',[c],'先确认对象粒度、同名异人或版本，不据名称自动合并。');
      if (!validFocus.has(reading)) flag('reading_type_unresolved',[c],'需回查证据并确认阅读类型，不能自动猜类。');
      if (prior && (!types.has(prior) || prior!==r.type)) flag('type_boundary_mismatch',[c],'旧建议与当前类型规则不一致；只标记，不迁移。');
      if (r.status==='candidate_pool'||r.status==='review_separate_focus') flag(r.status,[c],r.reason);
      if (r.status==='exclude_role'||r.status==='mention_only') flag(r.status,[c],r.reason);
      if (r.collisions?.length) flag('field_alias_collision',[c],r.collisions.map(x=>x.key+' ← '+x.names.join('、')).join('；'));
      const unmapped=r.field_alignment?.filter(f=>f.status==='unmapped').map(f=>f.input)??[];
      if (unmapped.length) flag('unmapped_fields',[c],unmapped.join('、'));
      if (identity&&valid) collect(groups,identity,c);
      const name=normalize(record.subject_label);
      if (name&&identity&&valid) collect(names,name,c);
      if (valid&&identity&&pool.has(reading)&&r.status==='candidate_pool') collect(poolGroups,reading,c);
    }
    for (const list of groups.values()) {
      if (new Set(list.map(c=>c.recommended_type||'reading:'+c.reading_type)).size>1)
        flag('same_identity_multiple_types',list,'同一已标识对象出现不同类型或范围；核对是否把整体、图页、场址或词义混为一体。');
    }
    for (const list of names.values()) {
      if (new Set(list.map(c=>c.identity_key)).size>1)
        flag('same_label_multiple_identities',list,'名称一致但身份键不同；比对来源后才可决定保留或合并。');
    }
    const discovery_candidates=[];
    for (const [key,list] of poolGroups) {
      // Require at least two distinct identities attached to two distinct source positions.
      if (new Set(list.map(c=>c.identity_key)).size<2 || new Set(list.map(c=>c.locator)).size<2) continue;
      discovery_candidates.push({reading_type:key,records:list.map(c=>c.id),status:'unreviewed',
        locators:[...new Set(list.map(c=>c.locator))],
        question:'这是同一个重复出现的类型边界，还是多个不同的研究焦点？先回看来源，再决定是否起草类型或子类提案。'});
    }
    return {stage:4,profile:profile.profile,cases,issues,discovery_candidates,
      source_check:'仅检查定位格式，不读取正文、不验证史实；同书多处不是多源互证。',
      taxonomy_changed:false,ku_written:false,relations_written:false,historical_findings_confirmed:false};
  };
}
// Node and generated HTML both run the same logic.
function createAdapterForAudit(profile) {
  return typeof module!=='undefined'&&module.exports
    ?require('./adapter.js').createAdapter(profile):createAdapter(profile);
}
if(typeof module!=='undefined'&&module.exports)module.exports={createBoundaryAudit};
