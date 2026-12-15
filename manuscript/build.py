"""Generate both editable manuscripts, preserving display equations as Office Math.

Usage: python3 manuscript/build.py <output-directory>
Requires python-docx and Pillow. Use the optional LM_ROMAN_DIR environment
variable to select the Latin Modern Roman OTF files from a TeX distribution.
The English edition uses the Times New Roman fallback when they are absent.
"""
from io import BytesIO
from pathlib import Path
import os
import re
import uuid
import sys
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as VAlign
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align, WD_TAB_ALIGNMENT as Tab
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.shared import Mm, Pt, RGBColor
from lxml import etree
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).parent
REPO = "https://github.com/qqhgdkktu/cubic-matching"
SERIF = "Times New Roman"
BLUE = "1B405B"
REFS = [
    ('H. Chu and S. Fujita. Removable matchings in cubic graphs. Preprint, 10 December 2026. Theorem 1.1 and Problem 5.2, pp. 2, 13. ',
     'arXiv:2612.16664v1', 'https://arxiv.org/pdf/2612.16664v1#page=13'),
    ('P. Legault. An upper bound of 7n/6 for the minimum size 2EC on cubic 3-edge connected graphs. Preprint, 2017. ',
     'arXiv:1706.01609', 'https://arxiv.org/abs/1706.01609'),
    ('M. Rosenfeld. The number of cycles in 2-factors of cubic graphs. Discrete Mathematics 84 (1990), 285–294. ',
     'doi:10.1016/0012-365X(90)90133-3', 'https://doi.org/10.1016/0012-365X(90)90133-3'),
    ('B. D. McKay and A. Piperno. Practical graph isomorphism, II. Journal of Symbolic Computation 60 (2014), 94–112. ',
     'doi:10.1016/j.jsc.2013.09.003', 'https://doi.org/10.1016/j.jsc.2013.09.003'),
    ('F. Barahona and A. R. Mahjoub. On two-connected subgraph polytopes. Discrete Mathematics 147 (1995), 19–34. ',
     'doi:10.1016/0012-365X(94)00255-H', 'https://doi.org/10.1016/0012-365X(94)00255-H'),
    ('S. Boyd, S. Iwata and K. Takazawa. Finding 2-factors closer to TSP tours in cubic graphs. SIAM Journal on Discrete Mathematics 27 (2013), 918–939. ',
     'doi:10.1137/110843514', 'https://doi.org/10.1137/110843514'),
    ('House of Graphs. Cubic graphs. Accessed 15 December 2026. ',
     'https://houseofgraphs.org/Cubic', 'https://houseofgraphs.org/Cubic'),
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
    run.font.color.rgb = RGBColor.from_string(BLUE)
    h.append(run._r)
    p._p.append(h)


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


def empty_atom():
    """The unmarked K4 after both caps have been formed (Figure 2)."""
    im = Image.new('RGB', (1520, 648), 'white')
    d = ImageDraw.Draw(im)
    arc = [(120 + 1280*i/240, 432 - 1504*i*(240-i)/240**2)
           for i in range(241)]
    d.line(arc, fill='black', width=5)
    for x in (120, 1400):
        d.line([(760, 272), (x, 432), (760, 592)], fill='black', width=5)
        d.ellipse((x-20, 412, x+20, 452), outline='black', fill='white', width=5)
    d.line((760, 272, 760, 592), fill='#' + BLUE, width=11)
    for y in (272, 592):
        d.ellipse((744, y-16, 776, y+16), fill='black')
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
    for j,w in enumerate((30,45,85)):
        t.columns[j].width = Mm(w)
    for i, row in enumerate(rows):
        for j, txt in enumerate(row):
            cell = t.cell(i,j)
            cell.width = t.columns[j].width
            p = cell.paragraphs[0]
            p.alignment = Align.CENTER
            f = p.paragraph_format
            f.space_before = Pt(1.3)
            f.space_after = Pt(1.3)
            f.line_spacing = Pt(13.55)
            f.keep_with_next = True
            run = p.add_run(txt)
            run.bold = i==0
            run.font.size = Pt(11)
            border = elem('w:tcBorders')
            for pos in (['top','bottom'] if i==0 else ['bottom'] if i==len(rows)-1 else []):
                border.append(elem('w:'+pos, w__sz=5, w__val='single', w__color='303030'))
            cell._tc.get_or_add_tcPr().append(border)
    t.rows[0]._tr.get_or_add_trPr().append(elem('w:tblHeader'))


def latin_modern(doc):
    """Embed the editable Latin Modern typefaces when available locally."""
    candidates = []
    if os.environ.get('LM_ROMAN_DIR'):
        candidates.append(Path(os.environ['LM_ROMAN_DIR']))
    cache = Path.home() / 'Library/Caches/TectonicProject.Tectonic/bundles/data'
    if cache.is_dir():
        candidates.extend(sorted(cache.iterdir()))
    faces = ('regular', 'bold', 'italic')
    path = next((p for p in candidates if all(
        (p / f'lmroman10-{face}.otf').is_file() for face in faces)), None)
    if path is None:
        return SERIF
    family = 'Latin Modern Roman'
    table = next(r.target_part for r in doc.part.rels.values()
                 if r.reltype.endswith('/fontTable'))
    root = etree.fromstring(table.blob)
    desc = elem('w:font', w__name=family)
    desc.append(elem('w:altName', w__val=SERIF))
    desc.append(elem('w:family', w__val='roman'))
    desc.append(elem('w:pitch', w__val='variable'))
    for face in faces:
        data = bytearray((path / f'lmroman10-{face}.otf').read_bytes())
        key = uuid.uuid5(uuid.NAMESPACE_URL, f'urn:lmroman10:{face}')
        # OOXML uses the reversed 16-byte key twice on the first 32 bytes.
        for j in range(32):
            data[j] ^= key.bytes[15 - j % 16]
        font = Part(PackURI(f'/word/fonts/roman-{face}.odttf'),
                    'application/vnd.openxmlformats-officedocument.obfuscatedFont',
                    bytes(data), table.package)
        rel = table.relate_to(font, RT.FONT)
        desc.append(elem('w:embed' + face.title(), r__id=rel,
                         w__fontKey='{' + str(key).upper() + '}'))
    root.append(desc)
    table._blob = etree.tostring(root, encoding='UTF-8', xml_declaration=True,
                                 standalone=True)
    return family


def rule(p, edge, color, size, gap):
    border = elem('w:pBdr')
    border.append(elem('w:' + edge, w__sz=size, w__val='single',
                       w__color=color, w__space=gap))
    pp = p._p.get_or_add_pPr()
    pp.insert_element_before(border, 'w:tabs', 'w:spacing', 'w:ind', 'w:jc')


def configure(doc, ru, short, author):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(25)
    sec.top_margin = sec.bottom_margin = Mm(25)
    sec.header_distance, sec.footer_distance = Mm(9.4), Mm(12.5)
    sec.different_first_page_header_footer = True
    family = SERIF if ru else latin_modern(doc)
    print(f'{doc.core_properties.language}: {family}')
    # size, leading, space before, space after
    metrics = {
        'Normal': (11, 13.55, 0, 4),
        'Title': (17, 23, 0, 6),
        'Paper subtitle': (12, 15, 0, 15),
        'Byline': (11, 13.55, 0, 5),
        'Dateline': (10, 12, 0, 14),
        'Heading 1': (14.5, 18, 17, 12),
        'Footer': (11, 13.55, 0, 0),
        'Header': (10, 12, 0, 0),
        'Caption': (10, 12.5, 2, 6),
        'Reference': (10.5, 12.5, 0, 3) if ru else (10.5, 13.55, 0, 6),
        'Command': (9.5, 12, 0, 0),
        'Equation': (11, 16, 3, 7),
    }
    for key, (size, leading, before, after) in metrics.items():
        if key not in doc.styles:
            doc.styles.add_style(key, WD_STYLE_TYPE.PARAGRAPH).base_style = doc.styles['Normal']
        st = doc.styles[key]
        st.font.name = 'Courier New' if key == 'Command' else family
        st.font.size = Pt(size)
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.font.bold = key in ('Title', 'Byline', 'Heading 1')
        st.font.italic = key == 'Dateline'
        fmt = st.paragraph_format
        fmt.line_spacing = Pt(leading)
        fmt.space_before, fmt.space_after = Pt(before), Pt(after)
        fmt.widow_control = True
        fmt.keep_with_next = key in ('Title', 'Paper subtitle', 'Byline', 'Dateline', 'Heading 1')
        fmt.keep_together = key not in ('Normal',)
        fmt.alignment = Align.JUSTIFY if key == 'Normal' else Align.LEFT
        for e in st.element.xpath('./w:pPr/w:pBdr|./w:pPr/w:tabs|./w:rPr/w:spacing|./w:rPr/w:lang'):
            e.getparent().remove(e)
        for e in st.element.xpath('./w:rPr/w:rFonts'):
            for k in list(e.attrib):
                if 'theme' in k.lower():
                    del e.attrib[k]
        st.element.get_or_add_rPr().append(elem('w:lang', w__val=doc.core_properties.language))
    # A separate first-page header leaves the title rule unobstructed.
    h = sec.header.paragraphs[0]
    h.style = 'Header'
    h.paragraph_format.tab_stops.add_tab_stop(Mm(160), Tab.RIGHT)
    h.add_run(short).font.color.rgb = RGBColor.from_string(BLUE)
    h.add_run('\t' + author)
    rule(h, 'bottom', '000000', 3, 1)
    for footer in (sec.footer, sec.first_page_footer):
        p = footer.paragraphs[0]
        p.style = 'Footer'
        p.alignment = Align.CENTER
        p._p.append(elem('w:fldSimple', w__instr='PAGE'))


def math_text(node, text, italic=False):
    r = elem('m:r')
    properties = elem('m:rPr')
    if text.isspace() or text in ('⌈', '⌉'):
        properties.append(elem('m:nor'))
    else:
        properties.append(elem('m:sty', m__val='i' if italic else 'p'))
    r.append(properties)
    t = elem('m:t')
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    t.text = text
    r.append(t)
    node.append(r)


def math_tokens(node, text):
    for token in re.findall(r'mod|[sμqAc∑][₀₁₂ᵢ]|[a-zA-Zμ]|\s{2,}|.', text):
        if token[-1] in '₀₁₂ᵢ':
            sub = elem('m:sSub')
            main, index = elem('m:e'), elem('m:sub')
            math_text(main, token[0], token[0] != '∑')
            math_text(index, token[1].translate(str.maketrans('₀₁₂ᵢ', '012i')), token[1] == 'ᵢ')
            sub.extend([main, index])
            node.append(sub)
        elif token.isspace():
            if len(token) > 1:
                math_text(node, '\u2003\u2003')
        else:
            math_text(node, token, bool(re.fullmatch(r'[a-zA-Zμ]', token)))


def math_object(expr):
    """Produce native Office Math with editable delimiters and fractions."""
    om = elem('m:oMath')
    if '⌈' in expr:
        left, rest = expr.split('⌈')
        value, right = rest.split('⌉')
        num, den = value.split('/')
        math_tokens(om, left)
        delim = elem('m:d')
        props = elem('m:dPr')
        props.extend([elem('m:begChr', m__val='⌈'), elem('m:endChr', m__val='⌉'),
                      elem('m:grow', m__val=1)])
        ctrl = elem('m:ctrlPr')
        ctrl_font = elem('w:rPr')
        ctrl_font.append(elem('w:i', w__val=0))
        ctrl.append(ctrl_font)
        props.append(ctrl)
        delim.append(props)
        slot = elem('m:e')
        frac = elem('m:f')
        top, bottom = elem('m:num'), elem('m:den')
        math_tokens(top, num.strip('()'))
        math_tokens(bottom, den)
        frac.extend([top, bottom])
        slot.append(frac)
        delim.append(slot)
        om.append(delim)
        math_tokens(om, right)
    else:
        math_tokens(om, expr)
    return om


def bookmark(p, name, num):
    p._p.append(elem('w:bookmarkStart', w__id=num, w__name=name))
    p._p.append(elem('w:bookmarkEnd', w__id=num))


def equation(doc, source):
    expr, label = re.fullmatch(r'(.+?)\s+\((\d+)\)', source).groups()
    if label == '1':
        # The border belongs to the centre cell, not to the equation number.
        t = doc.add_table(rows=1, cols=3)
        t.autofit = False
        for i, size in enumerate((62, 36, 62)):
            t.columns[i].width = t.cell(0, i).width = Mm(size)
            cell = t.cell(0, i)
            cell.vertical_alignment = VAlign.CENTER
            p = cell.paragraphs[0]
            p.style = 'Equation'
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(2.5)
            if i == 1:
                box = elem('w:tcBorders')
                for edge in ('top', 'left', 'bottom', 'right'):
                    box.append(elem('w:' + edge, w__val='single', w__sz=3, w__color='000000'))
                cell._tc.get_or_add_tcPr().append(box)
                p.alignment = Align.CENTER
                p._p.append(math_object(expr))
            if i == 2:
                p.alignment = Align.RIGHT
                p.paragraph_format.right_indent = Mm(-1.8)
        t.rows[0]._tr.get_or_add_trPr().append(elem('w:cantSplit'))
    else:
        p = doc.add_paragraph(style='Equation')
        if label == '10':
            p.paragraph_format.line_spacing = 1.15
        tabs = p.paragraph_format.tab_stops
        tabs.add_tab_stop(Mm(80), Tab.CENTER)
        tabs.add_tab_stop(Mm(160), Tab.RIGHT)
        p.add_run('\t')
        p._p.append(math_object(expr))
        p.add_run('\t')
    bookmark(p, 'Eq' + label, int(label))
    p.add_run(f'({label})')


def crossref(p, text, name):
    link = elem('w:hyperlink', w__anchor=name)
    r = p.add_run(text)
    r.font.color.rgb = RGBColor.from_string(BLUE)
    link.append(r._r)
    p._p.append(link)


def inline(p, text):
    """Apply emphasis, subscripts and cross-references without rasterising prose."""
    tokens = re.compile(
        r'(\[[1-7](?:, [^\]]+)?\]|\((?:[1-9]|1[0-2])\)|(?:₃,₃|[₀₁₂₃₄ᵢₛ₋₊]+)|'
        r'(?<![A-Za-z/])(?:[a-zA-ZμΔε]|uv|ab|cd|xy|cz|wb|ba|uz|ar|vw|st|vr|rw)(?![a-zA-Z/])|[⌊⌋⌈⌉□∖⊆≤≥≠−∅≡²])')
    # Cardinalities form one object, so a line cannot wrap after an opening bar.
    pieces = re.split(r'(4\|S\|/15|s = \|S\||\|U\|)', text)
    if len(pieces) > 1:
        for i, piece in enumerate(pieces):
            if i % 2:
                p._p.append(math_object(piece))
            elif piece:
                inline(p, piece)
        return
    # Keep compact inequalities and numbered graph terminology together.
    text = re.sub(r'(?<=\d)-(?=[A-Za-zА-Яа-яЁё])', '‑', text)
    text = re.sub(r' +([≤≥=≠<>∖⊆+−]) +', r' \1 ', text)
    for j, chunk in enumerate(text.split('**')):
        if j % 2:
            r = p.add_run(chunk)
            if chunk in ('Proof.', 'Доказательство.'):
                r.italic = True
            else:
                r.bold = True
            continue
        for part in tokens.split(chunk):
            if not part:
                continue
            if re.fullmatch(r'\[[1-7](?:, [^\]]+)?\]', part):
                crossref(p, part, 'Ref' + part[1])
            elif re.fullmatch(r'\((?:[1-9]|1[0-2])\)', part):
                crossref(p, part, 'Eq' + part[1:-1])
            elif re.fullmatch(r'(?:₃,₃|[₀₁₂₃₄ᵢₛ₋₊]+)', part):
                r = p.add_run(part.translate(str.maketrans('₀₁₂₃₄ᵢₛ₋₊', '01234iS−+')))
                r.font.subscript = True
                r.italic = 'ᵢ' in part or 'ₛ' in part
            elif part in ('⌊','⌋','⌈','⌉','□','∖','⊆','≤','≥','≠','−','∅','≡','²'):
                p.add_run(part).font.name = 'STIX Two Math'
            else:
                r = p.add_run(part)
                if tokens.fullmatch(part) and part not in ('A', 'a', 'I', 'Δ'):
                    r.italic = True


def write(out, lang):
    ru = lang == 'ru'
    lines = (BASE / (lang + '.txt')).read_text(encoding='utf-8').splitlines()
    title, sub, author, date, short = [line[2:] for line in lines[:5]]
    doc = Document()
    meta = doc.core_properties
    meta.title = title.replace('|', ' ')
    meta.subject = sub
    meta.author = meta.last_modified_by = author
    meta.comments = ''
    meta.keywords = '2-removable matching, 3-connected cubic graph, Chu–Fujita Problem 5.2, arXiv:2612.16664'
    meta.language = 'ru-RU' if ru else 'en-US'
    configure(doc, ru, short, author)
    p = doc.add_paragraph(style='Title')
    rule(p, 'top', BLUE, 8, 17)
    p.add_run(title.replace('|', '\n'))
    doc.add_paragraph(sub, style='Paper subtitle')
    doc.add_paragraph(author, style='Byline')
    doc.add_paragraph(date, style='Dateline')
    reproduction = False
    for line in lines[5:]:
        if not line:
            continue
        if line.startswith('## '):
            reproduction = line[3:] in ('Reproduction', 'Воспроизведение')
            p = doc.add_paragraph(style='Heading 1')
            if line[3:] == 'References':
                p.paragraph_format.page_break_before = True
            p.paragraph_format.tab_stops.add_tab_stop(Mm(10))
            p.add_run(re.sub(r'^(\d+) +', r'\1\t', line[3:]))
        elif line.startswith('~ '):
            p = doc.add_paragraph(style='Caption')
            p.alignment = Align.CENTER if len(line) < 70 else Align.LEFT
            inline(p, line[2:])
        elif line.startswith('= '):
            previous = doc.paragraphs[-1].paragraph_format
            previous.keep_with_next = True
            previous.space_after = Pt(7)
            equation(doc, line[2:])
        elif line in ('! Diagram', '! EmptyAtom'):
            p = doc.add_paragraph()
            p.alignment = Align.CENTER
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.keep_with_next = True
            if line == '! EmptyAtom':
                pic = p.add_run().add_picture(empty_atom(), width=Mm(67))
                pic._inline.docPr.set('descr', 'K4')
            else:
                pic = p.add_run().add_picture(diagram(), width=Mm(96))
                pic._inline.docPr.set('descr', 'a–u–b, c–v–d, uv → ab, cd')
        elif line == '! Census':
            tabulate(doc, ru)
        elif line == '! Link':
            p = doc.add_paragraph(style='Caption')
            href(p, REPO, REPO)
        elif line == '! References':
            for j, (title, link, url) in enumerate(REFS, 1):
                p = doc.add_paragraph(style='Reference')
                bookmark(p, 'Ref' + str(j), 100 + j)
                p.paragraph_format.left_indent = Mm(8)
                p.paragraph_format.first_line_indent = Mm(-8)
                p.paragraph_format.tab_stops.add_tab_stop(Mm(8))
                p.add_run(f'[{j}]\t' + title)
                href(p, link, url)
        elif line == '! Commands':
            commands = ['lean/check.sh', 'python3 tests/check.py', 'python3 tests/binary.py',
                        'c++ -std=c++20 -O3 tests/independent.cpp -o /tmp/cubic-check',
                        '/tmp/cubic-check tests/fixtures']
            for i, cmd in enumerate(commands):
                p = doc.add_paragraph(cmd, style='Command')
                p.paragraph_format.keep_with_next = True
                if i == len(commands) - 1:
                    p.paragraph_format.space_after = Pt(5)
        else:
            p = doc.add_paragraph()
            if reproduction:
                p.paragraph_format.keep_together = True
                p.paragraph_format.keep_with_next = True
            if line.startswith(('**Abstract.', '**Аннотация.')):
                p.paragraph_format.space_after = Pt(12)
            if line.startswith(('Thus ε', 'Следовательно, подходят')):
                p.paragraph_format.space_before = Pt(7)
            inline(p, line)
    if reproduction:
        doc.paragraphs[-1].paragraph_format.keep_with_next = False
    doc.save(out / f'cubic-matching-{lang}.docx')


if __name__ == '__main__':
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True, exist_ok=True)
    for language in ('en', 'ru'):
        write(dest, language)
