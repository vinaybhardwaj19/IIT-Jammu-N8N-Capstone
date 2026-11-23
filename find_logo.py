import docx
import re

doc = docx.Document(r'C:\Users\HP\OneDrive\Documents\Enterprise_BI_Training_Report_GNDEC (1).docx')
for i, p in enumerate(doc.paragraphs[:30]):
    embeds = re.findall(r'r:embed="([^"]+)"', p._p.xml)
    if embeds:
        for emb in embeds:
            target = doc.part.rels[emb].target_ref
            print(f"Paragraph {i}: embed {emb} -> {target}")
