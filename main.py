import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import os
from compressor import PDFCompressor, CompressionLevel
from manipulator import PDFManipulator

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PDF Multi-Tool")
        self.geometry("800x600")
        
        self.compressor = PDFCompressor()
        self.manipulator = PDFManipulator()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Tab View
        self.tab_view = ctk.CTkTabview(self)
        self.tab_view.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        self.setup_compress_tab()
        self.setup_merge_tab()
        self.setup_split_tab()
        self.setup_convert_tab()

    def format_size(self, size_bytes):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"

    # --- COMPRESS TAB ---
    def setup_compress_tab(self):
        tab = self.tab_view.add("Compress")
        tab.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(tab, text="Decrease PDF File Size", font=("Arial", 18, "bold")).grid(row=0, column=0, pady=10)

        # Input
        input_frame = ctk.CTkFrame(tab)
        input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.comp_input = ctk.CTkEntry(input_frame, placeholder_text="Select PDF...")
        self.comp_input.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        ctk.CTkButton(input_frame, text="Browse", width=80, command=self.browse_compress).pack(side="right", padx=10)

        # Info
        self.comp_info_frame = ctk.CTkFrame(tab, fg_color="transparent")
        self.comp_info_frame.grid(row=2, column=0, padx=20, pady=5, sticky="ew")
        self.comp_orig_lbl = ctk.CTkLabel(self.comp_info_frame, text="Original: -", text_color="gray")
        self.comp_orig_lbl.pack(side="left", padx=10)
        self.comp_final_lbl = ctk.CTkLabel(self.comp_info_frame, text="Compressed: -", text_color="gray")
        self.comp_final_lbl.pack(side="right", padx=10)

        # Settings
        settings_frame = ctk.CTkFrame(tab)
        settings_frame.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(settings_frame, text="Level:").pack(side="left", padx=10)
        self.comp_level_var = ctk.StringVar(value="Screen (72 dpi)")
        self.comp_level_map = {
            "Screen (72 dpi)": CompressionLevel.SCREEN,
            "Ebook (150 dpi)": CompressionLevel.EBOOK,
            "Printer (300 dpi)": CompressionLevel.PRINTER,
            "Prepress (300 dpi)": CompressionLevel.PREPRESS
        }
        ctk.CTkOptionMenu(settings_frame, values=list(self.comp_level_map.keys()), variable=self.comp_level_var).pack(side="left", padx=10, pady=10)

        ctk.CTkButton(tab, text="Compress PDF", command=self.run_compress, height=40).grid(row=4, column=0, pady=20)
        
        self.comp_status = ctk.CTkLabel(tab, text="Ready", text_color="gray")
        self.comp_status.grid(row=5, column=0)
        
        self.comp_progress = ctk.CTkProgressBar(tab)
        self.comp_progress.grid(row=6, column=0, padx=20, pady=10, sticky="ew")
        self.comp_progress.set(0)

    def browse_compress(self):
        f = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if f:
            self.comp_input.delete(0, "end")
            self.comp_input.insert(0, f)
            try:
                self.comp_orig_lbl.configure(text=f"Original: {self.format_size(os.path.getsize(f))}", text_color="white")
                self.comp_final_lbl.configure(text="Compressed: -", text_color="gray")
            except: pass

    def run_compress(self):
        inp = self.comp_input.get()
        if not os.path.exists(inp): return
        
        out = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=f"compressed_{os.path.basename(inp)}")
        if not out: return

        self.comp_final_lbl.configure(text="Compressed: calculating...", text_color="gray")
        self.comp_progress.start()
        self.comp_status.configure(text="Compressing...", text_color="blue")
        
        level = self.comp_level_map[self.comp_level_var.get()]
        
        threading.Thread(target=self._compress_thread, args=(inp, out, level), daemon=True).start()

    def _compress_thread(self, inp, out, level):
        success = self.compressor.compress(inp, out, level)
        self.after(0, self._compress_done, success, out)

    def _compress_done(self, success, out_path):
        self.comp_progress.stop()
        if success:
            self.comp_progress.set(1)
            self.comp_status.configure(text="Success!", text_color="green")
            if os.path.exists(out_path):
                self.comp_final_lbl.configure(text=f"Compressed: {self.format_size(os.path.getsize(out_path))}", text_color="green")
            messagebox.showinfo("Done", "Compression Complete")
        else:
            self.comp_progress.set(0)
            self.comp_status.configure(text="Failed", text_color="red")
            messagebox.showerror("Error", "Compression Failed")

    # --- MERGE TAB ---
    def setup_merge_tab(self):
        tab = self.tab_view.add("Merge")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(tab, text="Merge Multiple PDFs", font=("Arial", 18, "bold")).grid(row=0, column=0, pady=10)

        self.merge_files = []
        self.merge_listbox = ctk.CTkTextbox(tab, height=200)
        self.merge_listbox.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.merge_listbox.configure(state="disabled")

        btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=10)
        
        ctk.CTkButton(btn_frame, text="Add Files", command=self.add_merge_files).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Clear", command=self.clear_merge_files, fg_color="red").pack(side="left", padx=10)

        ctk.CTkButton(tab, text="Merge Files", command=self.run_merge, height=40).grid(row=3, column=0, pady=20)
        
        self.merge_status = ctk.CTkLabel(tab, text="Ready", text_color="gray")
        self.merge_status.grid(row=4, column=0)

    def add_merge_files(self):
        files = filedialog.askopenfilenames(filetypes=[("PDF", "*.pdf")])
        if files:
            self.merge_files.extend(files)
            # Sort naturally helps with 001_, 002_
            self.merge_files.sort()
            self.update_merge_list()

    def clear_merge_files(self):
        self.merge_files = []
        self.update_merge_list()

    def update_merge_list(self):
        self.merge_listbox.configure(state="normal")
        self.merge_listbox.delete("0.0", "end")
        for f in self.merge_files:
            self.merge_listbox.insert("end", os.path.basename(f) + "\n")
        self.merge_listbox.configure(state="disabled")

    def run_merge(self):
        if not self.merge_files: return
        
        out = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile="merged.pdf")
        if not out: return

        self.merge_status.configure(text="Merging...", text_color="blue")
        threading.Thread(target=self._merge_thread, args=(out,), daemon=True).start()

    def _merge_thread(self, out):
        success = self.manipulator.merge_pdfs(self.merge_files, out)
        self.after(0, lambda: self.merge_status.configure(text="Done!" if success else "Failed", text_color="green" if success else "red"))
        if success: self.after(0, messagebox.showinfo, "Success", "Files merged successfully!")

    # --- SPLIT TAB ---
    def setup_split_tab(self):
        tab = self.tab_view.add("Split")
        tab.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(tab, text="Extract Pages from PDF", font=("Arial", 18, "bold")).grid(row=0, column=0, pady=10)

        input_frame = ctk.CTkFrame(tab)
        input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.split_input = ctk.CTkEntry(input_frame, placeholder_text="Source PDF...")
        self.split_input.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        ctk.CTkButton(input_frame, text="Browse", command=self.browse_split).pack(side="right", padx=10)

        self.split_range_entry = ctk.CTkEntry(tab, placeholder_text="Pages (e.g. 1-3, 5, 8)")
        self.split_range_entry.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(tab, text="Format: 1-5 for range, 1,3,5 for specific pages", text_color="gray", font=("Arial", 12)).grid(row=3, column=0)

        ctk.CTkButton(tab, text="Extract Pages", command=self.run_split, height=40).grid(row=4, column=0, pady=20)
        self.split_status = ctk.CTkLabel(tab, text="Ready", text_color="gray")
        self.split_status.grid(row=5, column=0)

    def browse_split(self):
        f = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if f:
            self.split_input.delete(0, "end")
            self.split_input.insert(0, f)

    def run_split(self):
        inp = self.split_input.get()
        ranges = self.split_range_entry.get()
        if not os.path.exists(inp) or not ranges: return
        
        out = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile="extracted.pdf")
        if not out: return

        self.split_status.configure(text="Splitting...", text_color="blue")
        threading.Thread(target=self._split_thread, args=(inp, out, ranges), daemon=True).start()

    def _split_thread(self, inp, out, ranges):
        success = self.manipulator.split_pdf(inp, out, ranges)
        self.after(0, lambda: self.split_status.configure(text="Done!" if success else "Failed", text_color="green" if success else "red"))
        if success: self.after(0, messagebox.showinfo, "Success", "Pages extracted successfully!")

    # --- CONVERT TAB ---
    def setup_convert_tab(self):
        tab = self.tab_view.add("Convert")
        tab.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(tab, text="Convert PDF to Images", font=("Arial", 18, "bold")).grid(row=0, column=0, pady=10)

        input_frame = ctk.CTkFrame(tab)
        input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.conv_input = ctk.CTkEntry(input_frame, placeholder_text="Source PDF...")
        self.conv_input.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        ctk.CTkButton(input_frame, text="Browse", command=self.browse_convert).pack(side="right", padx=10)

        settings_frame = ctk.CTkFrame(tab)
        settings_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        self.conv_fmt_var = ctk.StringVar(value="png")
        ctk.CTkOptionMenu(settings_frame, values=["png", "jpg"], variable=self.conv_fmt_var).pack(side="left", padx=10, pady=10)
        
        self.conv_dpi_entry = ctk.CTkEntry(settings_frame, placeholder_text="DPI (default 150)")
        self.conv_dpi_entry.insert(0, "150")
        self.conv_dpi_entry.pack(side="left", padx=10, pady=10)

        ctk.CTkButton(tab, text="Convert to Images", command=self.run_convert, height=40).grid(row=3, column=0, pady=20)
        self.conv_status = ctk.CTkLabel(tab, text="Ready", text_color="gray")
        self.conv_status.grid(row=4, column=0)

    def browse_convert(self):
        f = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if f:
            self.conv_input.delete(0, "end")
            self.conv_input.insert(0, f)

    def run_convert(self):
        inp = self.conv_input.get()
        if not os.path.exists(inp): return
        
        out_prefix = filedialog.asksaveasfilename(initialfile="page", title="Save Images Prefix")
        if not out_prefix: return

        fmt = self.conv_fmt_var.get()
        try: dpi = int(self.conv_dpi_entry.get())
        except: dpi = 150

        self.conv_status.configure(text="Converting...", text_color="blue")
        threading.Thread(target=self._convert_thread, args=(inp, out_prefix, fmt, dpi), daemon=True).start()

    def _convert_thread(self, inp, out, fmt, dpi):
        success = self.compressor.convert_to_images(inp, out, fmt, dpi)
        self.after(0, lambda: self.conv_status.configure(text="Done!" if success else "Failed", text_color="green" if success else "red"))
        if success: self.after(0, messagebox.showinfo, "Success", "PDF converted to images!")

if __name__ == "__main__":
    app = App()
    app.mainloop()
