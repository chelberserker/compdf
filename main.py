import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import os
from compressor import PDFCompressor, CompressionLevel

ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PDF Compressor")
        self.geometry("600x450")
        self.compressor = PDFCompressor()

        # Grid configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1) # Spacer row

        # Header
        self.header_label = ctk.CTkLabel(self, text="PDF Compressor", font=ctk.CTkFont(size=24, weight="bold"))
        self.header_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Input File Selection
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.input_label = ctk.CTkLabel(self.input_frame, text="Input PDF:")
        self.input_label.pack(side="left", padx=10, pady=10)
        
        self.input_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Select a PDF file...")
        self.input_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=10)
        
        self.browse_btn = ctk.CTkButton(self.input_frame, text="Browse", width=80, command=self.browse_file)
        self.browse_btn.pack(side="right", padx=10, pady=10)

        # File Info
        self.info_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.info_frame.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.original_size_label = ctk.CTkLabel(self.info_frame, text="Original Size: -", text_color="gray")
        self.original_size_label.pack(side="left", padx=10)
        
        self.final_size_label = ctk.CTkLabel(self.info_frame, text="Compressed Size: -", text_color="gray")
        self.final_size_label.pack(side="right", padx=10)

        # Settings
        self.settings_frame = ctk.CTkFrame(self)
        self.settings_frame.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        self.level_label = ctk.CTkLabel(self.settings_frame, text="Compression:")
        self.level_label.pack(side="left", padx=10, pady=10)

        self.level_var = ctk.StringVar(value="Screen (72 dpi) [Smallest]")
        self.level_map = {
            "Screen (72 dpi) [Smallest]": CompressionLevel.SCREEN,
            "Ebook (150 dpi) [Medium]": CompressionLevel.EBOOK,
            "Printer (300 dpi) [High]": CompressionLevel.PRINTER,
            "Prepress (300 dpi) [Best]": CompressionLevel.PREPRESS
        }
        self.level_menu = ctk.CTkOptionMenu(self.settings_frame, values=list(self.level_map.keys()), variable=self.level_var)
        self.level_menu.pack(side="left", padx=10, pady=10)

        # Action
        self.compress_btn = ctk.CTkButton(self, text="Compress PDF", command=self.start_compression, height=40, font=ctk.CTkFont(size=16, weight="bold"))
        self.compress_btn.grid(row=4, column=0, padx=20, pady=20)

        # Status
        self.status_label = ctk.CTkLabel(self, text="Ready", text_color="gray")
        self.status_label.grid(row=6, column=0, padx=20, pady=10)
        
        self.progress_bar = ctk.CTkProgressBar(self)
        self.progress_bar.grid(row=7, column=0, padx=20, pady=(0, 20), sticky="ew")
        self.progress_bar.set(0)

        self.current_output_path = None # Store output path to check size later


    def format_size(self, size_bytes):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"

    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if filename:
            self.input_entry.delete(0, "end")
            self.input_entry.insert(0, filename)
            
            # Update Original Size
            try:
                size = os.path.getsize(filename)
                self.original_size_label.configure(text=f"Original Size: {self.format_size(size)}", text_color="black")
                # Reset final size
                self.final_size_label.configure(text="Compressed Size: -", text_color="gray")
            except OSError:
                self.original_size_label.configure(text="Original Size: Error", text_color="red")

    def start_compression(self):
        input_path = self.input_entry.get()
        if not input_path or not os.path.exists(input_path):
            messagebox.showerror("Error", "Please select a valid input PDF file.")
            return

        level_str = self.level_var.get()
        level = self.level_map[level_str]

        # Ask for output location
        output_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            initialfile=f"compressed_{os.path.basename(input_path)}"
        )

        if not output_path:
            return # User cancelled
        
        self.current_output_path = output_path
        self.toggle_inputs(False)
        self.status_label.configure(text="Compressing... Please wait.", text_color="blue")
        self.progress_bar.start()
        
        # Reset final size display
        self.final_size_label.configure(text="Compressed Size: calculating...", text_color="gray")

        # Run in thread
        threading.Thread(target=self.run_compression, args=(input_path, output_path, level), daemon=True).start()

    def run_compression(self, input_path, output_path, level):
        success = False
        try:
            success = self.compressor.compress(input_path, output_path, level)
        except Exception as e:
            print(f"Error: {e}")
        
        self.after(0, self.compression_finished, success)

    def compression_finished(self, success):
        self.progress_bar.stop()
        self.progress_bar.set(0 if not success else 1)
        self.toggle_inputs(True)
        
        if success:
            # Update Final Size
            if self.current_output_path and os.path.exists(self.current_output_path):
                size = os.path.getsize(self.current_output_path)
                self.final_size_label.configure(text=f"Compressed Size: {self.format_size(size)}", text_color="green")
            
            self.status_label.configure(text="Compression Successful!", text_color="green")
            messagebox.showinfo("Success", "PDF compressed successfully!")
        else:
            self.final_size_label.configure(text="Compressed Size: Error", text_color="red")
            self.status_label.configure(text="Compression Failed.", text_color="red")
            messagebox.showerror("Error", "An error occurred during compression.")

    def toggle_inputs(self, enable):
        state = "normal" if enable else "disabled"
        self.browse_btn.configure(state=state)
        self.compress_btn.configure(state=state)
        self.level_menu.configure(state=state)
        self.input_entry.configure(state=state)

if __name__ == "__main__":
    app = App()
    app.mainloop()
