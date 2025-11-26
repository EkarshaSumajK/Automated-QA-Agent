import sys
try:
    from pypdf import PdfReader
except ImportError:
    try:
        import PyPDF2
        PdfReader = PyPDF2.PdfReader
    except ImportError:
        print("No PDF library found")
        sys.exit(1)

file_path = "/Users/ekarshasumajk/Desktop/ass/Assignment - 1.pdf"
try:
    with open(file_path, 'rb') as f:
        pdf_reader = PdfReader(f)
        content = ""
        for page in pdf_reader.pages:
            content += page.extract_text() + "\n"
    print(content)
except Exception as e:
    print(f"Error: {e}")
