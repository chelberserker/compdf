#!/bin/bash
# Clean up previous builds
rm -rf build dist *.spec

# Run PyInstaller
.venv/bin/pyinstaller --noconfirm --onefile --windowed --name "PDFCompressor" \
    --add-data ".venv/lib/python3.12/site-packages/customtkinter:customtkinter/" \
    --hidden-import "PIL._tkinter_finder" \
    --icon "icon.png" \
    main.py

echo "Build complete. Executable is in ./dist/PDFCompressor"
