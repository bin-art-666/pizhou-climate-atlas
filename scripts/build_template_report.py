"""Populate the retained user template; preserve untouched ZIP parts verbatim."""
from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
import json
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import template_report_content as content

ROOT=Path(__file__).resolve().parents[1]
TMP=ROOT/'outputs/template_report'
REFERENCE=TMP/'reference.docx'
OUT=ROOT/'reports/paper/邳州气象分析报告_模板版.docx'
original=Path('D:/AllFolders/Desktop/python理论.doc')
if sha256(original.read_bytes()).hexdigest()!='23b89eb880329426dd1a92732f8af118e3d41b990657eb4f86633187183438d5':
    raise ValueError('The retained template changed; inspect it again.')
doc=Document(REFERENCE)
patterns=[deepcopy(p._p) for p in doc.paragraphs]
body=doc._element.body
section=deepcopy(body.sectPr)
for node in list(body):body.remove(node)
body.append(section)
# The source's first page is a submission checklist, which is not part of the paper.
title_page=section.find(qn('w:titlePg'))
if title_page is not None:section.remove(title_page)
number=section.find(qn('w:pgNumType'))
number.set(qn('w:start'),'1')


def set_font(run,size=10.5,east='宋体',latin='Times New Roman',bold=False):
    run.font.name=latin;run.font.size=Pt(size);run.bold=bold
    run.font.color.rgb=RGBColor(0,0,0);run.font.underline=False
    fonts=run._element.get_or_add_rPr().rFonts
    fonts.set(qn('w:eastAsia'),east)


def paragraph(text='',pattern=27,size=10.5,east='宋体',bold=False,indent=True,align=None):
    node=deepcopy(patterns[pattern]);p=Paragraph(node,doc._body)
    p.clear()
    # Remove instructional run defaults, retaining the reference paragraph role.
    pr=node.get_or_add_pPr()
    inherited=pr.find(qn('w:rPr'))
    if inherited is not None:pr.remove(inherited)
    snap=OxmlElement('w:snapToGrid');snap.set(qn('w:val'),'0');pr.append(snap)
    p.paragraph_format.first_line_indent=Pt(size*2 if indent else 0)
    p.paragraph_format.line_spacing=1.5
    p.paragraph_format.space_before=Pt(6);p.paragraph_format.space_after=Pt(6)
    p.paragraph_format.widow_control=True
    p.paragraph_format.keep_with_next=False
    if align is not None:p.alignment=align
    set_font(p.add_run(text),size,east,bold=bold)
    body.insert(len(body)-1,node)
    return p


def heading(text,major=False,page=False):
    p=paragraph(text,pattern=36,size=12,east='黑体',bold=False,indent=False)
    p.paragraph_format.keep_with_next=True
    p.paragraph_format.space_before=Pt(10 if major else 7)
    p.paragraph_format.page_break_before=page
    outline=OxmlElement('w:outlineLvl');outline.set(qn('w:val'),'0' if major else '1');p._p.get_or_add_pPr().append(outline)
    return p


def link(paragraph,text,url):
    node=OxmlElement('w:hyperlink');node.set(qn('r:id'),paragraph.part.relate_to(url,RT.HYPERLINK,is_external=True))
    run=OxmlElement('w:r');pr=OxmlElement('w:rPr')
    font=OxmlElement('w:rFonts');font.set(qn('w:ascii'),'Times New Roman');font.set(qn('w:eastAsia'),'宋体');pr.append(font)
    size=OxmlElement('w:sz');size.set(qn('w:val'),'21');pr.append(size)
    underline=OxmlElement('w:u');underline.set(qn('w:val'),'single');pr.append(underline)
    run.append(pr);t=OxmlElement('w:t');t.text=text;run.append(t);node.append(run);paragraph._p.append(node)


title=paragraph(content.TITLE,pattern=25,size=16,east='黑体',indent=False,align=WD_ALIGN_PARAGRAPH.CENTER)
title.paragraph_format.keep_with_next=True
paragraph('作者姓名：【待填写】    学号：【待填写】',pattern=26,size=12,indent=False,align=WD_ALIGN_PARAGRAPH.CENTER)
abstract=paragraph('摘要：'+content.ABSTRACT,indent=False)
paragraph('关键词：'+content.KEYWORDS,indent=False)
paragraph(content.EN_TITLE,pattern=30,size=12,east='Times New Roman',bold=True,indent=False,align=WD_ALIGN_PARAGRAPH.CENTER)
paragraph('Author: [To be completed]    Student ID: [To be completed]',pattern=31,size=12,east='Times New Roman',indent=False,align=WD_ALIGN_PARAGRAPH.CENTER)
paragraph('Abstract: '+content.EN_ABSTRACT,pattern=33,east='Times New Roman',indent=False)
paragraph('Keywords: '+content.EN_KEYWORDS,pattern=34,east='Times New Roman',indent=False)

conclusion=False
for kind,value in content.blocks:
    if kind=='h1':
        conclusion=value.startswith('4．')
        heading(value,major=True,page=value.startswith('1．'))
    elif kind=='h2':heading(value)
    elif kind=='p':paragraph(value,size=12 if conclusion else 10.5)
    elif kind=='code':
        for index,line in enumerate(value.splitlines(),1):
            p=paragraph(f'{index:02d}  {line}',size=9,east='Consolas',indent=False)
            set_font(p.runs[0],9,'Consolas','Consolas')
            p.paragraph_format.line_spacing=1.05;p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0)
            p.paragraph_format.keep_with_next=index<len(value.splitlines())
    elif kind=='image':
        name,caption,width=value
        p=paragraph('',indent=False,align=WD_ALIGN_PARAGRAPH.CENTER)
        p.add_run().add_picture(str(ROOT/'outputs/research/figures'/name),width=Inches(width))
        p.paragraph_format.keep_with_next=True
        caption_p=paragraph(caption,indent=False,align=WD_ALIGN_PARAGRAPH.CENTER)
        caption_p.paragraph_format.space_before=Pt(2)
    elif kind=='table':
        caption,headers,rows,widths=value
        caption_p=paragraph(caption,indent=False,align=WD_ALIGN_PARAGRAPH.CENTER)
        caption_p.paragraph_format.keep_with_next=True
        t=doc.add_table(rows=1,cols=len(headers));t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
        # doc.add_table appends before sectPr, preserving content order.
        for column,width in zip(t.columns,widths):column.width=Inches(width)
        for cell,text in zip(t.rows[0].cells,headers):cell.text=str(text)
        for row in rows:
            cells=t.add_row().cells
            for cell,text in zip(cells,row):cell.text=str(text)
        repeated=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeated)
        for ri,row in enumerate(t.rows):
            split=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(split)
            for ci,cell in enumerate(row.cells):
                cell.width=Inches(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                borders=OxmlElement('w:tcBorders')
                for side in ['top','left','bottom','right']:
                    edge=OxmlElement('w:'+side);edge.set(qn('w:val'),'single');edge.set(qn('w:sz'),'4');edge.set(qn('w:color'),'D9D9D9');borders.append(edge)
                cell._tc.get_or_add_tcPr().append(borders)
                for p in cell.paragraphs:
                    p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.line_spacing=1.15
                    p.paragraph_format.space_before=Pt(3);p.paragraph_format.space_after=Pt(3)
                    for run in p.runs:set_font(run,10.5,bold=ri==0)

heading('参考文献',major=True,page=True)
for entry,url in content.REFERENCES:
    p=paragraph(entry,pattern=44,indent=False)
    numbering=OxmlElement('w:numPr');num_id=OxmlElement('w:numId');num_id.set(qn('w:val'),'0');numbering.append(num_id)
    p._p.get_or_add_pPr().append(numbering)
    p.paragraph_format.left_indent=Pt(18);p.paragraph_format.first_line_indent=Pt(-18)
    if url:link(p,'  获取链接',url)

self_title=paragraph('自我评价表',pattern=75,size=18,east='黑体',indent=False,align=WD_ALIGN_PARAGRAPH.CENTER)
self_title.paragraph_format.page_break_before=True
paragraph('【待填写】学年第【待填写】学期',pattern=76,size=15,east='黑体',indent=False,align=WD_ALIGN_PARAGRAPH.RIGHT)
for pattern,text in [
    (77,'学    院：    【待填写】'),
    (78,'课程名称：    Python程序设计语言    学分： 【待填写】'),
    (79,'学号姓名：    【待填写】'),
    (80,'考核方式：    课程论文'),
    (81,'考核内容：    研究论文'),
    (82,'论文题目：    '+content.TITLE),
    (83,'评    语：')]:
    p=paragraph(text,pattern=pattern,size=15,east='黑体',indent=False)
    p.paragraph_format.line_spacing=1.25
    p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(5)
    if pattern!=83:
        p.runs[0].font.underline=True
review=paragraph(content.SELF_REVIEW,pattern=84,size=15,indent=True)
review.paragraph_format.line_spacing=1.25

# Save an editable body through the object model, then retain every untouched
# reference package part byte-for-byte rather than resaving the whole template.
draft=TMP/'populated.docx';doc.save(draft)
editable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml'}
with ZipFile(REFERENCE) as source,ZipFile(draft) as generated,ZipFile(OUT,'w',ZIP_DEFLATED) as result:
    source_names=set(source.namelist())
    for info in source.infolist():
        data=generated.read(info.filename) if info.filename in editable else source.read(info.filename)
        result.writestr(info,data)
    for info in generated.infolist():
        if info.filename not in source_names:result.writestr(info,generated.read(info.filename))

text='\n'.join(value for kind,value in content.blocks if kind in ('p','h1','h2'))
count=len(re.findall(r'[\u4e00-\u9fff]',text))
abstract_count=len(re.findall(r'[\u4e00-\u9fff]',content.ABSTRACT))
assert count>5000, f'Main-text Chinese count too low: {count}'
assert 200<=abstract_count<=300, f'Abstract Chinese count: {abstract_count}'
assert len(content.KEYWORDS.split('；'))==5
preserved=[]
with ZipFile(REFERENCE) as source,ZipFile(OUT) as final:
    for name in source.namelist():
        if name not in editable:
            assert source.read(name)==final.read(name),f'Unexpected template change: {name}'
            preserved.append(name)
checks=dict(main_text_chinese_characters=count,abstract_chinese_characters=abstract_count,
            keywords=5,preserved_parts=len(preserved),source_sha256=sha256(original.read_bytes()).hexdigest(),
            output_sha256=sha256(OUT.read_bytes()).hexdigest(),author_fields='user will complete',
            output=str(OUT))
(TMP/'validation.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(checks,ensure_ascii=True))
