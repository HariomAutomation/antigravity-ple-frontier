from docx import Document
doc = Document('Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_Phase1_report_revB.docx')
for i, para in enumerate(doc.paragraphs):
    print(f"Para {i}: {para.text}")
