# Removable matchings in 3-connected cubic graphs

**Mikita Aharodni** · 12 December 2026, revised 15 December 2026

The [English](cubic-matching-en.tex) and [Russian](cubic-matching-ru.tex) LaTeX files are self-contained sources for the two published PDFs. The parallel [English](en.txt) and [Russian](ru.txt) text files supply the editable Word editions. When revising the argument, update both source formats in each language.

## Typeset PDFs

Run the following commands at the repository root with Tectonic. Alternatively compile each file twice with XeLaTeX in a TeX distribution that includes Latin Modern, babel with English and Russian, amsmath, amssymb, fontspec, booktabs, geometry, fancyhdr, xcolor and hyperref.

```sh
mkdir -p /tmp/cubic-paper/pdf
tectonic --outdir /tmp/cubic-paper/pdf manuscript/cubic-matching-en.tex
tectonic --outdir /tmp/cubic-paper/pdf manuscript/cubic-matching-ru.tex
```

The PDFs use the 11-point article class, A4 paper and a 160 mm text column. The English text uses Latin Modern. The Russian text uses Times New Roman when installed, with Liberation Serif as a fallback. The diagrams are drawn in LaTeX. No external figures or reference documents are required.

## Editable Word editions

Use Python 3.10 or later, python-docx, lxml and Pillow. For the English edition, set `LM_ROMAN_DIR` to the directory containing the three Latin Modern files `lmroman10-regular.otf`, `lmroman10-bold.otf` and `lmroman10-italic.otf` from a TeX distribution. The builder also looks in the macOS Tectonic cache. If these fonts are unavailable, it requests Times New Roman. For figure labels install an italic face of Times New Roman, Liberation Serif or DejaVu Serif.

```sh
python3 manuscript/build.py /tmp/cubic-paper/word
```

The builder reads a paragraph per line, with directives for headings, equations, the diagrams, the table and the bibliography. The twelve numbered displays are editable Office Math objects. The English file embeds [Latin Modern Roman](https://ctan.org/pkg/lm) by Bogusław Jackowski and Janusz Marian Nowacki. The Russian file requests Times New Roman.

To inspect the Word layout with LibreOffice, use a separate output directory. Word processors may substitute fonts and move page breaks.

```sh
mkdir -p /tmp/cubic-paper/preview
soffice --headless --convert-to pdf --outdir /tmp/cubic-paper/preview /tmp/cubic-paper/word/*.docx
```

To check the distributed files against the recorded hashes, run `shasum -a 256 -c verification/SHA256SUMS` from the repository root. Typesetting engines, font availability and build timestamps can change the hashes of newly built files.
