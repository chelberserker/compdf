from reportlab.pdfgen import canvas
from manipulator import PDFManipulator
from compressor import PDFCompressor
import os

# Setup
manipulator = PDFManipulator()
compressor = PDFCompressor()

def create_dummy_pdf(filename, text):
    c = canvas.Canvas(filename)
    c.drawString(100, 700, text)
    c.showPage()
    c.save()

# 1. Create dummy files
print("Creating dummy files...")
create_dummy_pdf("f1.pdf", "File 1 Content")
create_dummy_pdf("f2.pdf", "File 2 Content")
create_dummy_pdf("multipage.pdf", "Page 1")
# We need a proper multipage generator
c = canvas.Canvas("multipage_real.pdf")
for i in range(1, 6):
    c.drawString(100, 700, f"Page {i}")
    c.showPage()
c.save()

# 2. Test Merge
print("\nTesting Merge...")
if manipulator.merge_pdfs(["f1.pdf", "f2.pdf"], "merged_output.pdf"):
    print("Merge Success: merged_output.pdf created")
else:
    print("Merge Failed")

# 3. Test Split
print("\nTesting Split...")
if manipulator.split_pdf("multipage_real.pdf", "split_output.pdf", "1, 3-4"):
    # Should extract pages 1, 3, 4
    print("Split Success: split_output.pdf created")
    # Verify page count
    from pypdf import PdfReader
    reader = PdfReader("split_output.pdf")
    print(f"Split Page Count: {len(reader.pages)} (Expected 3)")
else:
    print("Split Failed")

# 4. Test Convert
print("\nTesting Convert...")
if compressor.convert_to_images("f1.pdf", "convert_test", "png", 72):
    print("Convert Success")
    if os.path.exists("convert_test_001.png"):
        print("Output file convert_test_001.png found")
    else:
        print("Output file MISSING")
else:
    print("Convert Failed")

# Cleanup
# os.remove("f1.pdf")
# os.remove("f2.pdf")
# os.remove("multipage.pdf")
# os.remove("multipage_real.pdf")
