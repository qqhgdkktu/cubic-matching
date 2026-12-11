# Manuscript sources

Each paragraph of [en.txt](en.txt) or [ru.txt](ru.txt) occupies one line. The renderer interprets heading marks, display equations, explicit page breaks and the figure, table and bibliography directives. The graph diagram is drawn directly from its specified vertices and edges. The editable Word files use native Office Math for the displayed equations.

To rebuild from the repository root with Python, python-docx, Pillow, LibreOffice and Times New Roman installed, run

```sh
python3 manuscript/build.py /tmp/cubic-paper
soffice --headless --convert-to pdf --outdir /tmp/cubic-paper /tmp/cubic-paper/*.docx
```

The supplied versions were rendered using python-docx 1.2.0, Pillow 13.0.0 and LibreOfficeDev 26.8.0.0.alpha0 on macOS. Font substitution and layout engines can change pagination. The PDF preserves the reviewed pagination. Build dates and document metadata may change binary hashes on regeneration.
