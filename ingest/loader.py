from langchain_community.document_loaders import PyPDFLoader
from tempfile import NamedTemporaryFile

def load_pdf(file):
    # Save uploaded file to a temp file
    with NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(file.read())
        tmp_path = tmp.name

    loader = PyPDFLoader(tmp_path)
    return loader.load()