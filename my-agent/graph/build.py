"""Build an offline navigation graph from approved repository chapter links, not new historical claims."""
import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINK = re.compile(r'\[([^\]\n]+)\]\(\.\./(04-knowledge/units/([^/]+)/([^\s)#/]+)\.md)(?:#[^)]*)?\)([^\n]*)')
KINDS = {'works':'作品／器物','publications':'出版物','terms':'术语','places':'地点',
         'persons':'人物','institutions':'机构','procedures':'工序／规程','events':'事件'}

def build(root, head, files):
    registry=(root/'02-sources/registry.md').read_text(encoding='utf-8')
    volumes=dict(re.findall(r'^\| wdh-(\d{2}) \| (I{1,2}) \|',registry,re.M))
    chapters, cards={},{}
    for n in range(1,38):
        i=f'{n:02d}'
        notes=f'chapters/{i}.md'
        text=(root/notes).read_text(encoding='utf-8')
        title=re.match(r'^# 第 (\d{2}) 章[｜|：:]\s*(.+)$',text,re.M)
        source=f'02-sources/original-markdown/chapter-{i}.md'
        if not title or title[1]!=i or i not in volumes or source not in files:
            raise ValueError(f'第 {i} 章标题、卷次或原书路径无法按仓库核对')
        chapters[i]=dict(id=i,title=title[2].strip(),volume=volumes[i],notes=notes,source=source)
        for label,path,kind,slug,tail in LINK.findall(text):
            if path not in files or kind not in KINDS:
                raise ValueError(f'{notes}: 未能解析知识卡 {path}')
            evidence=f'04-knowledge/quality/evidence/{kind}/{slug}.md'
            item=cards.setdefault(path,dict(id=path,title=label,kind=kind,slug=slug,
                evidence=evidence if evidence in files else None, chapters={}))
            page=re.search(r'(?<![A-Za-z])PDF\s*p\.\s*(\d+)(?![0-9]|\s*[-–—至])',tail,re.I)
            # An explicit single-page entry may be shown as an index hint, not every evidence page.
            entry=item['chapters'].setdefault(i,dict(label=label,pages=[]))
            if page and int(page[1]) not in entry['pages']:
                entry['pages'].append(int(page[1]))
    actual={x for x in files if re.fullmatch(r'04-knowledge/units/[^/]+/[^/]+\.md',x)}
    if actual!=set(cards):
        raise ValueError(f'知识卡覆盖不符：未挂章 {sorted(actual-set(cards))}；额外 {sorted(set(cards)-actual)}')
    if not re.fullmatch(r'[a-f0-9]{40}',head):
        raise ValueError('需要真实的 40 位 Git 提交号')
    return dict(snapshot=head,chapters=list(chapters.values()),cards=list(cards.values()),kinds=KINDS,
        formal_status='无独立验收的关系索引，本图不展示正式关系',
        counts=dict(chapters=len(chapters), cards=len(cards), chapter_links=sum(len(x['chapters']) for x in cards.values())))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=str(HERE.parent.parent))
    p.add_argument('--manifest',help='已核对 Git 文件路径与提交号的快照')
    p.add_argument('--snapshot',help='本地仓库作为输入时标明对应提交号')
    p.add_argument('--output',default=str(HERE/'世界现代设计史-交互知识图谱.html'))
    a=p.parse_args()
    root=Path(a.root).resolve()
    if a.manifest:
        m=json.loads(Path(a.manifest).read_text(encoding='utf-8'))
        files,head=set(m['paths']),m['head']
    else:
        files={f.relative_to(root).as_posix() for pattern in
            ('04-knowledge/units/*/*.md','04-knowledge/quality/evidence/*/*.md','02-sources/original-markdown/chapter-*.md')
            for f in root.glob(pattern) if f.is_file()}
        head=a.snapshot or ''
    data=build(root,head,files)
    template=(HERE/'template.html').read_text(encoding='utf-8')
    assert template.count('@@GRAPH_DATA@@')==1
    encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    Path(a.output).write_text(template.replace('@@GRAPH_DATA@@',encoded),encoding='utf-8')
    print(json.dumps(data['counts'],ensure_ascii=False))
