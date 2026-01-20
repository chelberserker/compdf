#!/bin/bash
set -e

# Define paths
APP_NAME="PDFMultiTool"
INSTALL_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/256x256/apps"

# Ensure directories exist
mkdir -p "$INSTALL_DIR"
mkdir -p "$DESKTOP_DIR"
mkdir -p "$ICON_DIR"

echo "Installing $APP_NAME..."

# Build the app to ensure we have the latest version
chmod +x build_app.sh
./build_app.sh

# Copy executable
if [ -f "dist/PDFCompressor" ]; then
    cp "dist/PDFCompressor" "$INSTALL_DIR/pdf-multi-tool"
    echo "Executable installed to $INSTALL_DIR/pdf-multi-tool"
else
    echo "Error: Build failed or executable not found."
    exit 1
fi

# Copy Icon
if [ -f "icon.png" ]; then
    cp "icon.png" "$ICON_DIR/pdf-multi-tool.png"
    echo "Icon installed to $ICON_DIR/pdf-multi-tool.png"
else
    echo "Warning: icon.png not found."
fi

# Copy Desktop file
if [ -f "PDFMultiTool.desktop" ]; then
    cp "PDFMultiTool.desktop" "$DESKTOP_DIR/"
    # Update icon and exec path in desktop file just in case
    sed -i "s|Exec=.*|Exec=$INSTALL_DIR/pdf-multi-tool|" "$DESKTOP_DIR/PDFMultiTool.desktop"
    echo "Desktop file installed to $DESKTOP_DIR/"
else
    echo "Error: PDFMultiTool.desktop not found."
    exit 1
fi

# Refresh desktop database
update-desktop-database "$DESKTOP_DIR" || true

echo "Installation Complete!"
echo "You can now find 'PDF Multi-Tool' in your applications menu."
