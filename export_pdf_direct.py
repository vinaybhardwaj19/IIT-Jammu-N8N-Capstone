import os
import shutil
import win32com.client

docx_path = r"c:\Users\HP\Downloads\IIT PROJECT 1\Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.docx"
pdf_path = r"c:\Users\HP\Downloads\IIT PROJECT 1\Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.pdf"

print("Opening Word...")
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0

try:
    print(f"Opening {docx_path} ...")
    doc = word.Documents.Open(docx_path, ReadOnly=True)
    print(f"Exporting to {pdf_path} ...")
    # wdFormatPDF = 17
    doc.SaveAs2(pdf_path, FileFormat=17)
    doc.Close(False)
    print("Export successful!")
except Exception as e:
    print("Error:", e)
finally:
    word.Quit()

if os.path.exists(pdf_path):
    size = os.path.getsize(pdf_path)
    print(f"SUCCESS: Master PDF generated ({size} bytes)")
    
    # Copy to Project 2 and OneDrive
    p2_pdf = r"c:\Users\HP\Downloads\IIT PROJECT 2\Vinay_Bhardwaj_Two_Project_Internship_Report.pdf"
    shutil.copyfile(pdf_path, p2_pdf)
    print(f"Copied to {p2_pdf}")
    
    try:
        docs_pdf = r"C:\Users\HP\OneDrive\Documents\Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.pdf"
        shutil.copyfile(pdf_path, docs_pdf)
        print(f"Copied to {docs_pdf}")
    except Exception as exc:
        print(f"OneDrive copy note: {exc}")
else:
    print("ERROR: PDF was not generated.")
