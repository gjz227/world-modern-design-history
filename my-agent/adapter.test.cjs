'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const profile=require('./type-profile.json');
const {createAdapter}=require('./adapter.js');
const adapt=createAdapter(profile);
test('手册 15 类覆盖完整，恰好八类直接映射，且所有分支都不写卡写边',()=>{
  assert.equal(new Set(profile.crosswalk.map(r=>r.key)).size,15);
  assert.equal(Object.keys(profile.types).length,8);
  assert.deepEqual(new Set(profile.crosswalk.filter(r=>r.target).map(r=>r.target)),new Set(Object.keys(profile.types)));
  for(const row of profile.crosswalk){
    const result=adapt({reading_type:row.key});
    assert.equal(result.type,row.target);
    assert.equal(result.ku_written,false);
    assert.equal(result.relations_written,false);
    if(row.target) assert.ok(result.content_fields.length>5);
    else assert.equal(result.status,'candidate_pool');
  }
});
test('未刊档案、建筑、流派不自动并类；换对象须重新消歧',()=>{
  for(const key of ['archive','building','culture']) {
    assert.equal(adapt({reading_type:key}).type,null);
    assert.ok(adapt({reading_type:key}).alternatives.length>0);
    assert.equal(adapt({reading_type:key,changes_focus:true}).status,'review_separate_focus');
  }
  for(const key of ['claim','cluster','constructor','works','未识别']) assert.equal(adapt({reading_type:key}).status,'needs_type_review');
});
test('可建卡角色只是必要条件；只识别不准入，重复身份不新建',()=>{
  for (const role of profile.roles.excluded) assert.equal(adapt({reading_type:'person',role,has_assertion:true}).status,'exclude_role');
  assert.equal(adapt({reading_type:'work',has_assertion:false,necessary_endpoint:false}).status,'mention_only');
  assert.equal(adapt({reading_type:'work',role:'subject',identity:'uncertain',has_assertion:true}).status,'type_schema_only');
  assert.equal(adapt({reading_type:'work',identity:'same'}).status,'existing_identity_review');
  assert.equal(adapt({reading_type:'work',role:'subject',identity:'distinct',has_assertion:true}).status,'type_schema_ready_not_admitted');
});
test('旧字段按类型对照，未知键或冲突无法静默写入',()=>{
  const work=adapt({reading_type:'work',fields:['material_medium','medium','creator','coordinates','constructor']});
  assert.deepEqual(work.field_alignment.map(x=>x.status),['alias','known','known','unmapped','unmapped']);
  assert.deepEqual(work.collisions,[{key:'medium',names:['material_medium','medium']}]);
  assert.equal(adapt({reading_type:'procedure',fields:['process_steps']}).field_alignment[0].canonical,'steps');
  assert.equal(adapt({reading_type:'event',fields:['date_range','key_participants','outcome']}).field_alignment[2].canonical,'result');
  assert.equal(adapt({reading_type:'place',fields:['location_coords']}).field_alignment[0].status,'unmapped');
});
test('所有字段都有说明与层；优先字段不是必填值',()=>{
  for(const item of Object.values(profile.types)) {
    assert.equal(new Set(item.fields.map(f=>f.key)).size,item.fields.length);
    for(const field of item.fields) assert.ok(field.rule && field.layer);
    for(const target of Object.values(item.aliases)) assert.ok(item.fields.some(f=>f.key===target));
  }
  const work=adapt({reading_type:'work'});
  assert.ok(work.content_fields.some(f=>f.key==='creator' && f.layer.startsWith('关系')));
  for(const k of ['title','evidence_status','source_count','last_verified','review_due']) assert.ok(work.metadata.some(f=>f.key===k));
  assert.equal(work.last_verified,undefined);
  assert.equal(work.confidence,undefined);
});
test('拒绝章节正文、事实值、伪验证和不受控输入',()=>{
  for(const key of ['chapter','title','fact','last_verified','relations','sources']) assert.throws(()=>adapt({reading_type:'work',[key]:'x'}),TypeError);
  assert.throws(()=>adapt({reading_type:'work',fields:[{field:'date',value:'x'}]}),TypeError);
  assert.throws(()=>adapt({reading_type:'work',role:'invented'}),TypeError);
  assert.throws(()=>adapt({reading_type:'work',has_assertion:'false'}),TypeError);
});
