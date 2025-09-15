import os
import io
import docx
import pandas as pd

def load_txt(file_bytes: bytes):
    return file_bytes.decode("utf-8")

def load_md(file_bytes: bytes):
    return file_bytes.decode("utf-8")

def load_docx(file_bytes: bytes):
    file_stream = io.BytesIO(file_bytes)
    doc = docx.Document(file_stream)
    return "\n".join([para.text for para in doc.paragraphs])

def load_csv(file_bytes: bytes):
    file_stream = io.BytesIO(file_bytes)
    df = pd.read_csv(file_stream)
    return df.to_string(index=False)

def load_xlsx(file_bytes: bytes):
    file_stream = io.BytesIO(file_bytes)
    df = pd.read_excel(file_stream)
    return df.to_string(index=False)

def load_file(file_obj, filename: str):
    """
    Detect file format and extract text.
    """
    ext = os.path.splitext(filename)[1].lower()
    file_bytes = file_obj.read()  # ✅ read raw bytes from UploadFile

    if ext == ".pdf":
        from .pdf_processing import get_pdf_text
        # pass BytesIO instead of SpooledTemporaryFile
        return get_pdf_text([io.BytesIO(file_bytes)])
    elif ext == ".txt":
        return load_txt(file_bytes)
    elif ext == ".md":
        return load_md(file_bytes)
    elif ext == ".docx":
        return load_docx(file_bytes)
    elif ext == ".csv":
        return load_csv(file_bytes)
    elif ext == ".xlsx":
        return load_xlsx(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
