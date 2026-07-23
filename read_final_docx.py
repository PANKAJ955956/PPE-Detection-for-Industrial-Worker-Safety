import zipfile
import xml.etree.ElementTree as ET
import os

def read_docx(file_path):
    try:
        with zipfile.ZipFile(file_path) as docx:
            xml_content = docx.read('word/document.xml')
            root = ET.fromstring(xml_content)
            
            namespaces = {
                'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
            }
            
            text_parts = []
            for para in root.findall('.//w:p', namespaces):
                para_text = []
                for run in para.findall('.//w:r', namespaces):
                    text_el = run.find('w:t', namespaces)
                    if text_el is not None and text_el.text:
                        para_text.append(text_el.text)
                if para_text:
                    text_parts.append(''.join(para_text))
            
            return '\n'.join(text_parts)
    except Exception as e:
        return f"Error reading docx: {e}"

if __name__ == '__main__':
    docx_path = r"f:\NOIDA SEC 63\SMART BRIDGE PVT. LTD\PROJECTS\PPE_Detection_Project_Documentation FINAL\PPE_Detection_Project_Documentation.docx"
    print(f"Reading: {docx_path}")
    text = read_docx(docx_path)
    
    out_dir = r"f:\NOIDA SEC 63\SMART BRIDGE PVT. LTD\PROJECTS\PPE_Detection_Project_Documentation FINAL\PROJECT FILE\scratch"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "final_docx_content.txt")
    
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"Successfully wrote docx content to {out_path} (length: {len(text)})")
