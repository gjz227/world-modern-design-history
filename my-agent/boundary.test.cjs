'use strict';
const assert=require('node:assert/strict');
const {test}=require('node:test');
const run=require('./boundary.js').createBoundaryAudit(require('./type-profile.json'));
// All records below are synthetic objects generated in memory; never persisted as history.
const record=(id, type, identity=id, n=1)=>({
  id, identity_key:identity, decision:{reading_type:type},
  source:{doc_id:'wdh-01',chapter_id:'01',source_file:'02-sources/original-markdown/chapter-01.md',
    physical_page:n,figure_or_span:'结构测试定位，不对应实际对象'}
});
const batch=(...records)=>({stage:3,records});
const codes=result=>result.issues.map(x=>x.code);
test('阶段四要求阶段三批次；空批次无发现、无写入',()=>{
  assert.throws(()=>run({stage:1,records:[]}));
  assert.throws(()=>run(batch(record('a','work'),record('a','term'))));
  const r=run(batch());
  assert.equal(r.stage,4);
  assert.equal(r.ku_written,false);
  assert.equal(r.historical_findings_confirmed,false);
  assert.deepEqual(r.discovery_candidates,[]);
});
test('同一身份跨类型、同一名称跨身份只标记不改类',()=>{
  const a={...record('a','work','one'),subject_label:'结构测试'};
  const b={...record('b','term','one'),proposed_type:'work'};
  const c={...record('c','publication','two'),subject_label:'结构测试'};
  const r=run(batch(a,b,c));
  for(const code of ['type_boundary_mismatch','same_identity_multiple_types','same_label_multiple_identities'])
    assert.ok(codes(r).includes(code));
  assert.equal(r.taxonomy_changed,false);
});
test('没有两个相互区别的对象和定位，就不提重复边界线索',()=>{
  const a=record('a','building','one',1);
  const b=record('b','building','two',1);
  const c=record('c','building','one',2);
  assert.deepEqual(run(batch(a,b)).discovery_candidates,[]);
  assert.deepEqual(run(batch(a,c)).discovery_candidates,[]);
  const d=record('d','building','two',2);
  assert.equal(run(batch(a,d)).discovery_candidates[0].status,'unreviewed');
  delete d.source.figure_or_span;
  const limited=run(batch(a,d));
  assert.ok(codes(limited).includes('source_locator_gap'));
  assert.deepEqual(limited.discovery_candidates,[]);
});
test('未获支持的字段、角色及身份单列，不认定史实是否成立',()=>{
  const a=record('a','work');
  a.decision.fields=['medium','material_medium','coordinates'];
  const b=record('b','archive');
  b.decision.role='mention_only';
  delete b.identity_key;
  const r=run(batch(a,b));
  for(const code of ['exclude_role','identity_needs_review','field_alias_collision','unmapped_fields']) assert.ok(codes(r).includes(code));
});
