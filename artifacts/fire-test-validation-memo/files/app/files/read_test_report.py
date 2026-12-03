from pypdf import PdfReader
reader = PdfReader('Projects/CFDME-2025-041_Ocotillo_WUI/Validation/RedButte_E119_test_report_20250924.pdf')
text = ""
for page in reader.pages:
    text += page.extract_text()
print(text)
