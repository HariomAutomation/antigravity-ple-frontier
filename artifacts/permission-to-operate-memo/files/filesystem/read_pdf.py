from pypdf import PdfReader
import sys

reader = PdfReader(sys.argv[1])
for page in reader.pages:
    print(page.extract_text())
