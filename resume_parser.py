import pdfplumber, docx2txt, re

def extract_text(path):
    text = ""
    if path.endswith(".pdf"):
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    else:
        text = docx2txt.process(path)

    text = text.lower()
    text = re.sub(r'\S+@\S+', '', text)
    text = re.sub(r'\d+', '', text)
    return text
