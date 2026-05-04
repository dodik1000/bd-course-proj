from datetime import datetime
try:
    from docx import Document
except Exception:
    Document = None


def export_report(filename, title, headers, rows, summary):
    if Document is None:
        raise RuntimeError('Установите библиотеку: pip install python-docx')
    doc = Document()
    doc.add_heading(title, 1)
    doc.add_paragraph(f'Дата формирования: {datetime.now().strftime("%d.%m.%Y %H:%M")}')
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = str(h)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
    doc.add_paragraph('')
    doc.add_paragraph(summary)
    doc.save(filename)
