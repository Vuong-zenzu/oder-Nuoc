import os
import zipfile
import xml.etree.ElementTree as ET

def extract_text(docx_path):
    try:
        with zipfile.ZipFile(docx_path) as docx:
            xml_content = docx.read('word/document.xml')
            tree = ET.fromstring(xml_content)
            # Find all text nodes. The namespace is usually required.
            # Namespaces in docx are tricky, but verify by checking 'w:t' tags.
            # A simple way to get all text is to iterate.
            text = []
            for elem in tree.iter():
                if elem.tag.endswith('}t'):
                    if elem.text:
                        text.append(elem.text)
                elif elem.tag.endswith('}p'):
                    text.append('\n')
            return "".join(text)
    except Exception as e:
        return f"Error extracting {docx_path}: {e}"

files = [f for f in os.listdir('.') if f.endswith('.docx') and not f.startswith('~$')]

with open('extracted_requirements.txt', 'w', encoding='utf-8') as out:
    for f in files:
        out.write(f"--- START OF {f} ---\n")
        content = extract_text(f)
        out.write(content)
        out.write(f"\n--- END OF {f} ---\n\n")

print("Extraction complete.")
