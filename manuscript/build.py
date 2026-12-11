"""Generate both editable manuscripts, preserving display equations as Office Math.

Usage: python3 manuscript/build.py <output-directory>
Requirements: python-docx, Pillow. Render with LibreOffice and Times New Roman.
"""
from io import BytesIO
from pathlib import Path
import re
import sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).parent
REPO = "https://github.com/qqhgdkktu/cubic-matching"
FONT = "Times New Roman"
REFS = [
    ('H. Chu and S. Fujita. Removable matchings in cubic graphs. Preprint, 10 December 2026. Theorem 1.1 and Problem 5.2, pp. 2, 13. ',
     'arXiv:2612.16664v1', 'https://arxiv.org/pdf/2612.16664v1#page=13'),
    ('P. Legault. An upper bound of 7n/6 for the minimum size 2EC on cubic 3-edge connected graphs. Preprint, 2017. ',
     'arXiv:1706.01609', 'https://arxiv.org/abs/1706.01609'),
    ('M. Rosenfeld. The number of cycles in 2-factors of cubic graphs. Discrete Mathematics 84 (1990), 285–294. ',
     'doi:10.1016/0012-365X(90)90133-3', 'https://doi.org/10.1016/0012-365X(90)90133-3'),
    ('B. D. McKay and A. Piperno. Practical graph isomorphism, II. Journal of Symbolic Computation 60 (2014), 94–112. ',
     'doi:10.1016/j.jsc.2013.09.003', 'https://doi.org/10.1016/j.jsc.2013.09.003'),
]


def elem(name, **attrs):
    result = OxmlElement(name)
    for k, v in attrs.items():
        result.set(qn(k.replace('__', ':')), str(v))
    return result


def href(p, text, url):
    h = elem('w:hyperlink')
    h.set(qn('r:id'), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    run = p.add_run(text)
    run.font.color.rgb = RGBColor.from_string('173F66')
    h.append(run._r)
    p._p.append(h)


def formula(p, text):
    # The compact linear fractions are also used in the inline mathematics.
    math = elem('m:oMath')
    for s in re.split(r'(\s{2,})', text.strip()):
        r = elem('m:r')
        prop = elem('m:rPr')
        prop.append(elem('m:sty', m__val='p'))
        r.append(prop)
        t = elem('m:t')
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        t.text = '    ' if s.isspace() else s
        r.append(t)
        math.append(r)
    p._p.append(math)
    p.alignment = Align.CENTER


def diagram():
    # Coordinates are deliberately fixed: u and v have two independent
    # pairs of external neighbours. No unidentified edges are implied.
    im = Image.new('RGB', (1680, 400), 'white')
    d = ImageDraw.Draw(im)
    for path in ['/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf',
                 'timesi.ttf', 'LiberationSerif-Italic.ttf', 'DejaVuSerif-Italic.ttf']:
        try:
            font = ImageFont.truetype(path, 64)
            break
        except OSError:
            continue
    else:
        raise RuntimeError('A serif italic font is required.')
    for x, labels, sign in [(150,'aub',-1), (560,'cvd',1), (1120,'ab',-1), (1530,'cd',1)]:
        d.line((x,55,x,345), fill='black', width=6)
        for label,y in zip(labels, (55,200,345) if len(labels)==3 else (55,345)):
            new = label in 'uv'
            d.ellipse((x-17,y-17,x+17,y+17), outline='black', fill='white' if new else 'black',width=5)
            d.text((x+sign*56,y-7),label,fill='black',font=font,anchor='mm')
    for x in range(178,525,39):
        d.line((x,200,x+23,200), fill='black',width=5)
    d.line((752,200,928,200), fill='black', width=5)
    d.line([(894,174),(932,200),(894,226)], fill='black',width=5)
    buf = BytesIO()
    im.save(buf, format='PNG')
    buf.seek(0)
    return buf


def tabulate(doc, ru):
    head = ('n','Графы','Максимумы') if ru else ('n','Graphs','Maximum sizes')
    rows = [head, ('4','1','2 × 1'), ('6','2','3 × 2'), ('8','4','4 × 4'),
            ('10','14','4 × 1,   5 × 13'), ('12','57','5 × 1,   6 × 56'),
            ('14','341','6 × 4,   7 × 337')]
    t = doc.add_table(rows=len(rows),cols=3)
    t.autofit = False
    for j,w in enumerate((1.1,1.7,3.7)):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        for j, txt in enumerate(row):
            cell = t.cell(i,j)
            cell.width = t.columns[j].width
            p = cell.paragraphs[0]
            p.alignment = Align.CENTER
            f = p.paragraph_format
            f.space_before = Pt(1.3)
            f.space_after = Pt(1.3)
            f.line_spacing = 1.0
            run = p.add_run(txt)
            run.bold = i==0
            run.font.size = Pt(11)
            border = elem('w:tcBorders')
            for pos in (['top','bottom'] if i==0 else ['bottom'] if i==len(rows)-1 else []):
                border.append(elem('w:'+pos, w__sz=5, w__val='single', w__color='303030'))
            cell._tc.get_or_add_tcPr().append(border)
    t.rows[0]._tr.get_or_add_trPr().append(elem('w:tblHeader'))


def write(out, lang):
    ru = lang == 'ru'
    body = (BASE/(lang+'.txt')).read_text().splitlines()
    doc = Document()
    meta = doc.core_properties
    meta.title = body[0][2:]
    meta.subject = 'Chu–Fujita Problem 5.2, arXiv:2612.16664'
    meta.author = meta.last_modified_by = meta.comments = ''
    meta.keywords = '2-removable matching, 3-connected cubic graph, spanning subgraph'
    meta.language = 'ru-RU' if ru else 'en-US'
    section = doc.sections[0]
    section.page_width,section.page_height = Inches(8.5),Inches(11)
    section.left_margin = section.right_margin = Inches(1)
    section.top_margin = section.bottom_margin = Inches(1)
    section.header_distance = section.footer_distance = Inches(.52)
    for sty in ['Normal','Title','Heading 1','Footer','Header','Caption']:
        st = doc.styles[sty]
        st.font.name = FONT
        st.font.size = Pt({'Title':18,'Heading 1':15,'Footer':10.5,'Header':10,'Caption':10.5}.get(sty,12))
        st.font.color.rgb=RGBColor(0,0,0)
        st.font.bold = sty in ('Title','Heading 1')
        st.font.italic = False
        fmt = st.paragraph_format
        fmt.line_spacing = 1.10 if sty=='Normal' else 1.0
        fmt.space_before,fmt.space_after = Pt(7 if sty=='Heading 1' else 0),Pt(5)
        for e in st.element.xpath('./w:pPr/w:pBdr'):
            e.getparent().remove(e)
        for e in st.element.xpath('./w:rPr/w:rFonts'):
            for k in list(e.attrib):
                if 'theme' in k.lower(): del e.attrib[k]
        st.element.get_or_add_rPr().append(elem('w:lang', w__val=meta.language))
    footer = section.footer.paragraphs[0]
    footer.alignment=Align.CENTER
    footer._p.append(elem('w:fldSimple',w__instr='PAGE'))
    first = True
    new_page = False
    def para(style='Normal'):
        nonlocal first, new_page
        p = doc.add_paragraph(style=style)
        if new_page or first:
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.page_break_before = new_page
        first = new_page = False
        return p
    for line in body:
        if not line: continue
        if line == '@@':
            new_page = True
        elif line.startswith('# '):
            p = para('Title')
            p.alignment = Align.CENTER
            p.add_run(line[2:].replace(' в 3-связных', '\nв 3-связных'))
        elif line.startswith('## '):
            para('Heading 1').add_run(line[3:])
        elif line.startswith('~ '):
            p = para('Caption')
            p.alignment = Align.CENTER if len(line)<70 else Align.LEFT
            p.paragraph_format.keep_with_next = False
            p.add_run(line[2:])
        elif line.startswith('= '):
            formula(para(), line[2:])
        elif line == '! Diagram':
            p = para()
            p.alignment = Align.CENTER
            p.paragraph_format.keep_with_next = True
            pic = p.add_run().add_picture(diagram(),width=Inches(4.5))
            pic._inline.docPr.set('descr', 'a–u–b, c–v–d, uv → ab, cd')
        elif line == '! Census':
            tabulate(doc,ru)
        elif line == '! Link':
            p = para('Caption')
            href(p,REPO,REPO)
        elif line == '! References':
            for j,(title,link,url) in enumerate(REFS,1):
                p=para()
                p.paragraph_format.left_indent=Inches(.28)
                p.paragraph_format.first_line_indent=Inches(-.28)
                p.paragraph_format.space_after=Pt(10)
                p.add_run(f'[{j}]  '+title)
                href(p,link,url)
        elif line == '! Commands':
            for s in ['lean/check.sh','python3 tests/check.py','python3 tests/binary.py',
                      'c++ -std=c++20 -O3 tests/independent.cpp -o /tmp/cubic-check',
                      '/tmp/cubic-check tests/fixtures']:
                p=para()
                p.paragraph_format.space_after=Pt(1)
                r=p.add_run(s)
                r.font.size=Pt(10)
                r.font.name='Courier New'
        else:
            p = para()
            p.alignment=Align.JUSTIFY
            for i,part in enumerate(line.split('**')):
                if i%2: p.add_run(part).bold=True
                else:
                    for part2 in re.split(r'(?<![\w/])([a-zA-ZμΔε](?:[₀₁₂ᵢ′]+)?)(?![\w/])',part):
                        r=p.add_run(part2)
                        if re.fullmatch(r'[a-zA-ZμΔε][₀₁₂ᵢ′]*',part2) and part2 not in ('A','a','I'):
                            r.italic=True
    doc.save(out/f'cubic-matching-{lang}.docx')


if __name__ == '__main__':
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True,exist_ok=True)
    for language in ('en','ru'):
        write(dest,language)
