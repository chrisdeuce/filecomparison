import os
import sys
import zipfile
import xml.etree.ElementTree as ET
import re
import io

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# ====================== XML STRUCTURE COMPARISON ======================
def clean_xml(xml_bytes: bytes) -> str:
    try:
        root = ET.fromstring(xml_bytes)
    except Exception:
        return ""

    # Remove Word-specific rsid attributes (they change on every edit/save)
    def remove_rsid(element):
        ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        rsid_attrs = [
            ns + "rsidR", ns + "rsidRPr", ns + "rsidRDefault",
            ns + "rsidP", ns + "rsidTr", ns + "rsid"
        ]
        for attr in list(element.attrib.keys()):
            if any(a in attr for a in rsid_attrs) or "rsid" in attr.lower():
                del element.attrib[attr]
        for child in list(element):
            remove_rsid(child)

    remove_rsid(root)

    # Serialize to string
    xml_str = ET.tostring(root, encoding="unicode", method="xml")
    xml_str = re.sub(r"<\?xml.*?\?>", "", xml_str, flags=re.DOTALL).strip()
    # Normalize whitespace between tags
    xml_str = re.sub(r">\s+<", "><", xml_str)
    return xml_str


def compare_document_xml(file1: str, file2: str) -> bool:
    try:
        with zipfile.ZipFile(file1) as z1, zipfile.ZipFile(file2) as z2:
            xml1 = z1.read("word/document.xml")
            xml2 = z2.read("word/document.xml")
        return clean_xml(xml1) == clean_xml(xml2)
    except Exception as e:
        print(f"XML comparison error: {e}")
        return False


# ====================== DOWNLOAD FROM DRIVE ======================
def download_file(service, file_id: str, destination: str):
    request = service.files().get_media(fileId=file_id)
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    fh.seek(0)
    with open(destination, "wb") as f:
        f.write(fh.read())


# ====================== MAIN ======================
if __name__ == "__main__":
    os.makedirs("docs", exist_ok=True)

    file1_id = os.getenv("DRIVE_FILE1_ID")
    file2_id = os.getenv("DRIVE_FILE2_ID")
    creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    if not all([file1_id, file2_id, creds_path]):
        print("❌ Missing required environment variables")
        sys.exit(1)

    try:
        creds = Credentials.from_service_account_file(creds_path)
        service = build("drive", "v3", credentials=creds)

        print("📥 Downloading files...")
        download_file(service, file1_id, "docs/file1.docx")
        download_file(service, file2_id, "docs/file2.docx")
        print("✅ Files downloaded")

        print("🔍 Comparing XML structure (word/document.xml)...")
        if compare_document_xml("docs/file1.docx", "docs/file2.docx"):
            print("✅ PASSED - Contents and XML structure are the same")
            sys.exit(0)
        else:
            print("❌ FAILED - Contents or XML structure differ")
            sys.exit(1)

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)