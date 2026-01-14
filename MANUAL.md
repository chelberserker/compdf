# PDF Compressor - User Manual

## Overview
The PDF Compressor is a simple desktop tool designed to reduce the file size of your PDF documents without complex configurations.

## Interface Guide

### 1. Selecting a File
- Click the **Browse** button on the right side of the "Input PDF" field.
- A file dialog will appear. Find and select the PDF you wish to compress.
- Once selected, the **Original Size** of the file will be displayed below the input field.

### 2. Choosing Compression Level
Select one of the following options from the dropdown menu to control the output quality and size:

| Setting | DPI | Description | Best For |
| :--- | :--- | :--- | :--- |
| **Screen** | 72 | Lowest quality, smallest file size. Images are heavily downsampled. | Email attachments, viewing on mobile screens. |
| **Ebook** | 150 | Medium quality. | Reading on tablets/laptops, general web distribution. |
| **Printer** | 300 | High quality. | Printing on standard home/office printers. |
| **Prepress** | 300 | Highest quality. Colors are preserved accurately. | Professional printing, archiving. |

### 3. Compressing
1.  Click the large **Compress PDF** button.
2.  A "Save As" dialog will appear, asking where you want to save the new file.
    - *Default Name*: `compressed_[original_name].pdf`
3.  Click **Save**.
4.  A progress bar will show activity.
    - *Note: Large files may take a few seconds or minutes depending on your computer speed.*

### 4. Results
- Upon completion, a popup message will visually confirm success.
- The **Compressed Size** label will update to show you the new file size.
- If the new size is not small enough, try selecting a lower quality setting (e.g., switch from *Ebook* to *Screen*) and running it again.

## Troubleshooting

**"Ghostscript not found" Error**
- The app uses a system tool called `gs` (Ghostscript).
- **Fix**: Open your terminal and run: `sudo apt install ghostscript`

**File size increased?**
- If your PDF is already highly optimized or contains very little graphical content (mostly text), "Compressing" it might slightly add overhead structure, resulting in a similar or slightly larger size. This is normal behavior for PDF distillation.

**App doesn't open?**
- Try running it from the terminal `./PDFCompressor` to see if any error messages appear.
