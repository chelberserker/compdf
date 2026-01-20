from pypdf import PdfWriter, PdfReader
import os

class PDFManipulator:
    def __init__(self):
        pass

    def merge_pdfs(self, file_paths: list[str], output_path: str) -> bool:
        """
        Merges list of PDF files into one.
        Args:
            file_paths: List of absolute paths to PDF files.
            output_path: Destination path.
        """
        try:
            merger = PdfWriter()
            for pdf in file_paths:
                merger.append(pdf)
            
            merger.write(output_path)
            merger.close()
            return True
        except Exception as e:
            print(f"Merge error: {e}")
            return False

    def split_pdf(self, input_path: str, output_pattern: str, page_ranges: str) -> bool:
        """
        Extracts specific pages from a PDF.
        Args:
            input_path: Source PDF.
            output_path: Destination for extracted pages.
            page_ranges: String like "1-3, 5, 8" (1-based indexing).
        """
        try:
            reader = PdfReader(input_path)
            writer = PdfWriter()
            
            # Parse page ranges
            pages_to_keep = set()
            parts = [p.strip() for p in page_ranges.split(',')]
            
            total_pages = len(reader.pages)
            
            for part in parts:
                if '-' in part:
                    start, end = map(int, part.split('-'))
                    # Convert to 0-based, inclusive of end
                    for i in range(start - 1, end):
                        if 0 <= i < total_pages:
                            pages_to_keep.add(i)
                else:
                    i = int(part) - 1
                    if 0 <= i < total_pages:
                        pages_to_keep.add(i)
            
            sorted_pages = sorted(list(pages_to_keep))
            
            if not sorted_pages:
                raise ValueError("No valid pages selected")

            for page_num in sorted_pages:
                writer.add_page(reader.pages[page_num])
                
            writer.write(output_pattern)
            writer.close()
            return True
        except Exception as e:
            print(f"Split error: {e}")
            return False
