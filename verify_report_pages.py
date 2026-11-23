import pypdf

reader = pypdf.PdfReader(r"c:\Users\HP\Downloads\IIT PROJECT 1\Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.pdf")
print("Total pages:", len(reader.pages))
for i in range(len(reader.pages)):
    txt = reader.pages[i].extract_text()
    first_line = txt.strip().split("\n")[0] if txt.strip() else "EMPTY / IMAGE ONLY"
    first_line = first_line.encode("ascii", "replace").decode("ascii")
    print(f"Page {i+1:2d}: chars={len(txt):4d} | {first_line[:55]}")
