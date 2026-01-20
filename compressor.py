import subprocess
import os
from enum import Enum
import shutil

class CompressionLevel(Enum):
    SCREEN = "/screen"      # 72 dpi
    EBOOK = "/ebook"        # 150 dpi
    PRINTER = "/printer"    # 300 dpi
    PREPRESS = "/prepress"  # 300 dpi, preserves color
    DEFAULT = "/default"    # wide variety

class PDFCompressor:
    def __init__(self):
        self.gs_command = self._check_gs_installed()

    def _check_gs_installed(self) -> str:
        """Checks if Ghostscript is installed and returns the command."""
        cmd = shutil.which('gs')
        if not cmd:
            # Fallback for Windows if we were supporting it, but this is Ubuntu
            cmd = shutil.which('gswin64c') 
        if not cmd:
            raise FileNotFoundError("Ghostscript not found. Please ensure 'gs' is installed.")
        return cmd

    def compress(self, input_path: str, output_path: str, level: CompressionLevel = CompressionLevel.SCREEN) -> bool:
        """
        Compresses the PDF using Ghostscript.
        
        Args:
            input_path: Path to the source PDF.
            output_path: Path for the compressed PDF.
            level: CompressionLevel enum.
        
        Returns:
            True if successful, False otherwise.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")

        # Basic GS command structure for PDF compression
        command = [
            self.gs_command,
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.4",
            f"-dPDFSETTINGS={level.value}",
            "-dNOPAUSE",
            "-dQUIET",
            "-dBATCH",
            f"-sOutputFile={output_path}",
            input_path
        ]

        try:
            subprocess.run(command, check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error during compression: {e}")
            return False

    def convert_to_images(self, input_path: str, output_prefix: str, format: str = "png", dpi: int = 150) -> bool:
        """
        Converts PDF pages to images.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")
            
        device = "png16m" if format == "png" else "jpeg"
        # Output pattern for multiple pages: prefix_%03d.fmt
        output_pattern = f"{output_prefix}_%03d.{format}"
        
        command = [
            self.gs_command,
            f"-sDEVICE={device}",
            "-dTextAlphaBits=4",
            "-dGraphicsAlphaBits=4",
            f"-r{dpi}",
            "-dNOPAUSE",
            "-dQUIET",
            "-dBATCH",
            f"-sOutputFile={output_pattern}",
            input_path
        ]
        
        try:
            subprocess.run(command, check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error during conversion: {e}")
            return False
