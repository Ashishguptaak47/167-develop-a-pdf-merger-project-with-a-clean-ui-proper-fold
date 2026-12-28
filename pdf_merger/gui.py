import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pdf_merger.core import PDFMergerEngine

class PDFMergerGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PDF Merger Studio")
        self.geometry("720x520")
        self.minsize(640, 480)
        
        self.file_list = []  # List of dicts: {'path': ..., 'filename': ..., 'pages': ..., 'range': ...}
        
        self._setup_styles()
        self._create_widgets()
        
    def _setup_styles(self):
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#f5f5f7")
        self.style.configure("TLabel", background="#f5f5f7", font=("Helvetica", 10))
        self.style.configure("Header.TLabel", font=("Helvetica", 14, "bold"))
        self.style.configure("TButton", font=("Helvetica", 9), padding=5)
        self.configure(background="#f5f5f7")

    def _create_widgets(self):
        # Header
        header_frame = ttk.Frame(self)
        header_frame.pack(fill=tk.X, px=15, py=10)
        ttk.Label(header_frame, text="📄 PDF Merger Studio", style="Header.TLabel").pack(side=tk.LEFT)

        # Main Container
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, px=15, py=5)

        # Treeview (Table)
        columns = ("filename", "pages", "range", "path")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("filename", text="File Name")
        self.tree.heading("pages", text="Total Pages")
        self.tree.heading("range", text="Page Range (e.g. 1-3, 5)")
        self.tree.heading("path", text="Full Path")
        
        self.tree.column("filename", width=180)
        self.tree.column("pages", width=90, anchor="center")
        self.tree.column("range", width=160)
        self.tree.column("path", width=220)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.bind("<Double-1>", self._on_edit_range)

        # Sidebar Controls
        sidebar = ttk.Frame(self)
        sidebar.pack(fill=tk.X, px=15, py=10)
        
        ttk.Button(sidebar, text="➕ Add PDFs", command=self._add_files).pack(side=tk.LEFT, px=3)
        ttk.Button(sidebar, text="🔼 Move Up", command=lambda: self._move_item(-1)).pack(side=tk.LEFT, px=3)
        ttk.Button(sidebar, text="🔽 Move Down", command=lambda: self._move_item(1)).pack(side=tk.LEFT, px=3)
        ttk.Button(sidebar, text="❌ Remove", command=self._remove_file).pack(side=tk.LEFT, px=3)
        ttk.Button(sidebar, text="✏️ Edit Range", command=self._on_edit_range).pack(side=tk.LEFT, px=3)
        ttk.Button(sidebar, text="🗑️ Clear All", command=self._clear_files).pack(side=tk.LEFT, px=3)
        
        # Bottom Action Bar
        action_frame = ttk.Frame(self)
        action_frame.pack(fill=tk.X, px=15, py=10)
        
        self.progress = ttk.Progressbar(action_frame, orient=tk.HORIZONTAL, mode="determinate")
        self.progress.pack(fill=tk.X, py=5)
        
        self.status_lbl = ttk.Label(action_frame, text="Ready", font=("Helvetica", 9, "italic"))
        self.status_lbl.pack(side=tk.LEFT, py=2)
        
        ttk.Button(action_frame, text="🚀 Merge PDFs", command=self._start_merge).pack(side=tk.RIGHT, py=2)

    def _add_files(self):
        files = filedialog.askopenfilenames(filetypes=[("PDF Files", "*.pdf")])
        for f in files:
            try:
                info = PDFMergerEngine.get_pdf_info(f)
                item = {
                    "path": info["path"],
                    "filename": info["filename"],
                    "pages": info["pages"],
                    "page_range": f"1-{info['pages']}"
                }
                self.file_list.append(item)
            except Exception as e:
                messagebox.showerror("Error Loading File", f"Could not read {f}: {e}")
        self._refresh_tree()

    def _refresh_tree(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for item in self.file_list:
            self.tree.insert("", tk.END, values=(item["filename"], item["pages"], item["page_range"], item["path"]))

    def _move_item(self, direction):
        selected = self.tree.selection()
        if not selected:
            return
        idx = self.tree.index(selected[0])
        new_idx = idx + direction
        if 0 <= new_idx < len(self.file_list):
            self.file_list[idx], self.file_list[new_idx] = self.file_list[new_idx], self.file_list[idx]
            self._refresh_tree()
            self.tree.selection_set(self.tree.get_children()[new_idx])

    def _remove_file(self):
        selected = self.tree.selection()
        if not selected:
            return
        idx = self.tree.index(selected[0])
        del self.file_list[idx]
        self._refresh_tree()

    def _clear_files(self):
        self.file_list.clear()
        self._refresh_tree()

    def _on_edit_range(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return
        idx = self.tree.index(selected[0])
        item = self.file_list[idx]
        
        dialog = tk.Toplevel(self)
        dialog.title("Edit Page Range")
        dialog.geometry("300x120")
        dialog.resizable(False, False)
        dialog.grab_set()
        
        ttk.Label(dialog, text=f"Page range for {item['filename']} (1-{item['pages']}):").pack(py=5)
        entry = ttk.Entry(dialog, width=30)
        entry.insert(0, item["page_range"])
        entry.pack(py=5)
        
        def save():
            item["page_range"] = entry.get().strip()
            dialog.destroy()
            self._refresh_tree()
            
        ttk.Button(dialog, text="Save", command=save).pack(py=5)

    def _start_merge(self):
        if not self.file_list:
            messagebox.showwarning("No Files", "Please add at least one PDF file to merge.")
            return
            
        output_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")]
        )
        if not output_path:
            return
            
        self.progress["value"] = 0
        self.status_lbl.config(text="Merging PDFs...")
        
        def worker():
            try:
                def update_progress(curr, total):
                    pct = int((curr / total) * 100)
                    self.progress["value"] = pct
                    self.status_lbl.config(text=f"Processing {curr}/{total} files...")
                    
                PDFMergerEngine.merge(self.file_list, output_path, progress_callback=update_progress)
                self.status_lbl.config(text="Merge Complete!")
                messagebox.showinfo("Success", f"PDF successfully merged to:\n{output_path}")
            except Exception as e:
                self.status_lbl.config(text="Error occurred.")
                messagebox.showerror("Merge Error", f"Failed to merge PDFs: {e}")
            finally:
                self.progress["value"] = 0
                
        threading.Thread(target=worker, daemon=True).start()
