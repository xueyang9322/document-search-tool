from pypdf      import PdfReader

#打开PDF文件,返回值的格式为名为Pages的列表,Pages[i],就是第i+1列的内容
def read_pdf_pages(file_path):
    pages = []
    reader = PdfReader(file_path)
    for page in reader.pages:
        page_text = page.extract_text()
        pages.append(page_text or "")
    return pages
