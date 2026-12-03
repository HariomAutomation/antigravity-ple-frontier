from pypdf import PdfReader
reader = PdfReader('Firm/QA/CFDME_Validation_Procedure_rev2.pdf')
text = ""
for page in reader.pages:
    text += page.extract_text()
print(text)
