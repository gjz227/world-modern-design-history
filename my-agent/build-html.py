"""Generate the standalone, offline Step 1 browser deliverable."""
from pathlib import Path
from html import escape as e
import json

root=Path(__file__).resolve().parent
profile=json.loads((root/'type-profile.json').read_text(encoding='utf-8'))
def table(head,rows):
    return ('<div class="scroll"><table><thead><tr>'+''.join('<th scope="col">'+e(x)+'</th>' for x in head)+
            '</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>')
def options(items): return ''.join(f'<option value="{e(k)}">{e(v)}</option>' for k,v in items)
rows=profile['crosswalk']
types=profile['types']
mapping=table(['手册阅读类型','当前生产类型','边界','可能的不同焦点'],[
    [f"{r['label']} · {r['key']}",r['target'] or '待决，不自动归类',r['rule'],
     '；'.join(a['type']+'：'+a['focus'] for a in r['alternatives']) or '—'] for r in rows])
meta=table(['字段／字段组','适用性','填写规则'],[[m['key'],m['policy'],m['rule']] for m in profile['metadata']])
body=''.join('<dt>'+e(s['title'])+'</dt><dd>'+e(s['rule'])+'</dd>' for s in profile['sections'])
tabs=''.join(f'<a href="#type-{k}">{e(x["label"])}</a>' for k,x in types.items())
cards=[]
for k,x in types.items():
    aliases='；'.join(f'{a} → {b}' for a,b in x['aliases'].items()) or '本表未配置自动别名。'
    cards.append(f"""<article id="type-{k}"><h3>{e(x['label'])} <code>{k}</code></h3>
    <p>{e(x['subject'])}</p><p><b>边界：</b>{e(x['boundary'])}</p>
    <p><b>目录：</b> <code>04-knowledge/units/{e(x['folder'])}/</code></p>
    <p><b>子类：</b> {e(' · '.join(x['subtypes']) or '契约未列统一枚举，此处不补造。')}</p>
    <p><b>旧键对照：</b> {e(aliases)}</p>"""+table(['字段名','层','提示','填写规则'],
      [[f['key'],f['layer'],'优先核对' if f['priority'] else '按实际证据',f['rule']] for f in x['fields']])+'</article>')
roles=options([(k,k) for k in profile['roles']['admissible']+profile['roles']['excluded']])
binary='<option value="">未判断</option><option value="true">是</option><option value="false">否</option>'
src=''.join('<li>'+e(x)+'</li>' for x in profile['provenance'].values())
script=(root/'adapter.js').read_text(encoding='utf-8')
audit_script=(root/'boundary.js').read_text(encoding='utf-8')
data=json.dumps(profile,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
html=r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>知识元类型适配｜世界现代设计史 · My Agent</title>
<style>
:root{color-scheme:light;--ink:#202b27;--paper:#faf7f0;--surface:#fffdf8;--line:#d7dfd2;--accent:#215548;--dim:#4b625a}
*{box-sizing:border-box}html{scroll-padding-top:1rem}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.65 system-ui,"Microsoft YaHei",sans-serif}
header{background:#183d33;color:#f9f6eb;padding:3rem max(1.25rem,calc((100vw - 68rem)/2));border-bottom:6px solid #b98252}
h1{font-size:clamp(2rem,6vw,3.4rem);line-height:1.12;letter-spacing:.02em;margin:.55rem 0}h2{line-height:1.25}h3{margin-top:0}.kicker{letter-spacing:.14em;font-size:.82rem;font-weight:700}.tag{background:#d9eadc;color:#17392e;border-radius:1rem;display:inline-block;padding:.15rem .75rem;font-size:.9rem}
main{max-width:72rem;padding:1rem 1.25rem 3rem;margin:auto}nav{display:flex;gap:.45rem .95rem;flex-wrap:wrap;margin:1rem 0 2rem}
a{color:var(--accent);text-underline-offset:.2em}section,article{margin:1.75rem 0}article,.tool{padding:1rem 1.15rem;background:var(--surface);border:1px solid var(--line);border-radius:.7rem}
.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:.9rem}th,td{border-bottom:1px solid var(--line);padding:.55rem .7rem;text-align:left;vertical-align:top}th{background:#e9eee2;color:#234638}code{overflow-wrap:anywhere;color:#234638;font-size:.95em}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));gap:.8rem 1rem}label{display:block;font-weight:650}input,select,button{font:inherit;border:1px solid #769487;border-radius:.35rem;padding:.45rem .65rem;max-width:100%}
select,input{width:100%;background:white;color:#202b27}input[type=checkbox]{width:auto}.buttons{display:flex;gap:.7rem;flex-wrap:wrap;margin-top:1rem}button{cursor:pointer;background:var(--accent);color:white}button:disabled{opacity:.6;cursor:not-allowed}:focus-visible{outline:3px solid #bd6e2b;outline-offset:3px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f0f4ed;padding:.8rem;color:#233a31;border-radius:.35rem;font-size:.83rem}small,.muted,dd{color:var(--dim)}dt{font-weight:700}dd{margin:0 0 .6rem}
@media print{header{color:#111;background:white;padding:1rem 0}nav,.tool{display:none}article{break-inside:auto}th,tr{break-inside:avoid}a{color:inherit}}
</style></head><body>
<header><div class="kicker">MY AGENT / 世界现代设计史</div><h1>知识元类型适配</h1>
<p>15 类阅读识别 → 8 类入库契约 → 内容与字段对照</p><span class="tag">第 1 步 · 不处理章节</span></header>
<main><nav aria-label="页内导航"><a href="#simulate">试跑适配</a><a href="#map">15 类映射</a><a href="#common">共有字段</a><a href="#types">八类内容</a><a href="#audit">第 4 步边界审查</a><a href="#basis">依据与范围</a></nav>
<section id="simulate" class="tool"><h2>试跑：看规则，不造卡</h2>
<p>选一个已经判断的阅读类型。还没做语义判断的选项留空；这里不接收章正文和事实值。</p>
<form id="trial"><div class="grid">
<label>阅读类型<select id="reading_type" required><option value="">请选择</option>@@TYPES@@</select></label>
<label>认识论角色<select id="role"><option value="">未判断</option>@@ROLES@@</select></label>
<label>实体去重<select id="identity"><option value="">未判断</option><option value="same">同一对象</option><option value="distinct">不同对象</option><option value="uncertain">暂不能区分</option></select></label>
<label>有实质断言？<select id="has_assertion">@@BINARY@@</select></label>
<label>必要关系端点？<select id="necessary_endpoint">@@BINARY@@</select></label>
<label>字段名对照（可空）<input id="fields" placeholder="例如 material_medium, medium"></label>
</div><p><label><input id="changes_focus" type="checkbox"> 我在区分一个新的研究焦点</label></p>
<div class="buttons"><button type="submit">检查适配</button><button type="button" id="save" disabled>下载规则结果 JSON</button></div>
</form>
<p id="status" role="status">还未运行。</p><details id="result-box" hidden><summary>查看规则结果 JSON</summary><pre id="output"></pre></details>
<noscript><p>浏览器关闭了 JavaScript，可继续查阅下方全部静态分类和字段表。</p></noscript></section>
<section id="map"><h2>15 类阅读映射</h2>
<p>有实质知识、角色合规且能消歧，才有资格考虑建卡；这不是入库按钮。7 个不能无损纳入的类型保留候选，替代焦点须重新辨识。</p>@@MAP@@</section>
<section id="common"><h2>共享元数据和正文</h2>
<p>字段规定结构，不代表有真实值。没有核过就不写验证日期；没有独立来源就不升状态。</p>@@META@@<dl>@@BODY@@</dl></section>
<section id="types"><h2>8 类内容与字段</h2>
<p>优先核对项不是硬填项。创作、收藏、影响等归关系线索；需要单独证据才可能成为正式边。</p><nav aria-label="查看各类型">@@TABS@@</nav>@@CARDS@@</section>
<section id="audit" class="tool"><h2>第 4 步 · 边界审查与发现线索</h2>
<p>只接收第 3 步导出的判断 JSON（<code>{ "stage": 3, "records": [...] }</code>），不接收书稿。文件留在本机；未提供真实批次时，并无历史发现。</p>
<label>选择第 3 步批次 <input type="file" id="batch" accept=".json,application/json"></label>
<div class="buttons"><button type="button" id="scan" disabled>审查类型边界</button><button type="button" id="save-audit" disabled>下载审查结果 JSON</button></div>
<p id="audit-status" role="status">尚未输入真实批次。</p>
<details id="audit-box" hidden><summary>查看审查结果 JSON</summary><pre id="audit-output"></pre></details>
</section>
<section id="basis"><h2>依据与作业范围</h2><ul>@@SOURCES@@</ul>
<p><b>本阶段交付：</b>知识标准和分类、内容字段、规则对照工具。正式关系、人工抽验、图谱、专题统计与有证据的应用发现是后续阶段，不在此页预填结果。</p>
<p><b>后续边界审查：</b>等第 3 步产生带出处的类型判断后，第 4 步才用单独的批量审查脚本找宽泛类型、对象粒度、同名同物以及字段冲突；这些都是人工复核线索，不是已证实结论。</p>
<p><a href="https://github.com/gjz227/world-modern-design-history/tree/main/my-agent">查看 GitHub 中的 My Agent</a></p></section>
</main>
<script id="profile" type="application/json">@@DATA@@</script>
<script>
@@ENGINE@@
@@AUDIT_ENGINE@@
(() => {
  const get = id => document.getElementById(id);
  const profile=JSON.parse(get('profile').textContent);
  const adapt=createAdapter(profile);
  let result=null;
  const labels={needs_type_review:'类型待核',exclude_role:'角色不支持入库',mention_only:'仅提及',review_separate_focus:'另行判断研究焦点',candidate_pool:'保留候选',existing_identity_review:'已知对象，检查复用',type_schema_ready_not_admitted:'已有类型建议，尚未准入',type_schema_only:'仅给出类型与字段'};
  const clear=()=>{result=null;get('result-box').hidden=true;get('save').disabled=true;};
  get('trial').addEventListener('input',()=>{clear();get('status').textContent='输入已更改，请重新检查。';});
  get('trial').addEventListener('submit',event=>{
    event.preventDefault();clear();
    const req={reading_type:get('reading_type').value,changes_focus:get('changes_focus').checked};
    for(const key of ['role','identity','has_assertion','necessary_endpoint']){
      const value=get(key).value;
      if(value) req[key]=['true','false'].includes(value)?value==='true':value;
    }
    if(get('fields').value.trim()) req.fields=get('fields').value.split(/[,，、\s]+/).filter(Boolean);
    try {
      result=adapt(req);
      const extra=(result.collisions?.length?'；存在别名冲突':'')+(result.field_alignment?.some(x=>x.status==='unmapped')?'；有未映射字段':'');
      get('status').textContent=labels[result.status]+(result.type?'：'+result.type:result.reason?'：'+result.reason:'')+extra+'。未写入知识卡或关系。';
      get('output').textContent=JSON.stringify(result,null,2);
      get('result-box').hidden=false;
      get('result-box').open=true;
      get('save').disabled=false;
    } catch(error) {get('status').textContent=error.message;}
  });
  const download=(value,name)=>{
    if(!value)return;
    const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)+'\n'],{type:'application/json'}));
    const link=document.createElement('a');link.href=url;link.download=name;
    document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  get('save').addEventListener('click',()=>download(result,'ku-type-review.json'));
  const audit=createBoundaryAudit(profile);
  let auditResult=null, selectionVersion=0;
  const clearAudit=()=>{auditResult=null;get('audit-box').hidden=true;get('save-audit').disabled=true;};
  get('batch').addEventListener('change',()=>{
    selectionVersion+=1;clearAudit();
    get('scan').disabled=!get('batch').files.length;
    get('audit-status').textContent=get('scan').disabled?'尚未选择批次。':'已选文件，尚未审查。';
  });
  get('scan').addEventListener('click',async()=>{
    const file=get('batch').files[0];
    if(!file)return;
    const version=++selectionVersion;clearAudit();
    try{
      if(file.size>10*1024*1024)throw new Error('文件超过 10 MiB；请分批，或使用命令行。');
      const raw=await file.text();
      if(version!==selectionVersion)return;
      auditResult=audit(JSON.parse(raw.replace(/^\uFEFF/,'')));
      get('audit-status').textContent='该批次共 '+auditResult.cases.length+' 条判断；'+auditResult.issues.length+' 个待复核标记，'+auditResult.discovery_candidates.length+' 类重复边界线索。未验证史实。';
      get('audit-output').textContent=JSON.stringify(auditResult,null,2);
      get('audit-box').hidden=false;get('audit-box').open=true;get('save-audit').disabled=false;
    }catch(error){if(version===selectionVersion)get('audit-status').textContent='无法审查：'+error.message;}
  });
  get('save-audit').addEventListener('click',()=>download(auditResult,'ku-boundary-audit.json'));
})();
</script></body></html>
'''
for k,v in {
 'TYPES':options([(r['key'],r['label']+' · '+r['key']) for r in rows]),'ROLES':roles,'BINARY':binary,
 'MAP':mapping,'META':meta,'BODY':body,'TABS':tabs,'CARDS':''.join(cards),'SOURCES':src,'DATA':data,'ENGINE':script,'AUDIT_ENGINE':audit_script
}.items():
    html=html.replace('@@'+k+'@@',v)
(root/'知识元类型适配.html').write_text(html,encoding='utf-8')
