import tkinter as tk
from tkinter import ttk, messagebox
from barcode.codex import Code128
from barcode.writer import ImageWriter
from PIL import Image, ImageTk
import os
import platform
import re
import tempfile

# -------------------- Helpers --------------------
def get_reliable_font():
    """Return a font path that is likely to exist on the current OS, if any."""
    system = platform.system()
    if system == "Windows":
        paths = [
            r"C:\Windows\Fonts\tahoma.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\segoeui.ttf",
        ]
    elif system == "Darwin":
        paths = [
            "/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]
    else:
        paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]

    for p in paths:
        if os.path.exists(p):
            return p
    return None


def is_allowed_text(s: str) -> bool:
    """
    Keep it simple & predictable:
    - Allow only English letters A-Z/a-z, digits 0-9, and hyphen '-'
    - Example: ABC-12345
    """
    return bool(re.fullmatch(r"[0-9A-Za-z-]+", s))


# -------------------- App --------------------
class BarcodeApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Barcode Studio")
        self.root.geometry("1000x750")
        self.root.configure(bg="#f8f9fa")

        self.font_path = get_reliable_font()
        self.inputs = []
        self.generated_images = []  # keep PhotoImage references alive

        self.setup_ui()

    # ---------- Context menu for Entry ----------
    def add_context_menu(self, entry: tk.Entry):
        menu = tk.Menu(entry, tearoff=0)
        menu.add_command(label="Cut", command=lambda: entry.event_generate("<<Cut>>"))
        menu.add_command(label="Copy", command=lambda: entry.event_generate("<<Copy>>"))
        menu.add_command(label="Paste", command=lambda: entry.event_generate("<<Paste>>"))
        menu.add_separator()
        menu.add_command(label="Select All", command=lambda: entry.select_range(0, "end"))

        def show_menu(e):
            try:
                menu.tk_popup(e.x_root, e.y_root)
            finally:
                menu.grab_release()

        # Right-click: Windows/Linux = Button-3, macOS often = Button-2
        entry.bind("<Button-3>", show_menu)
        entry.bind("<Button-2>", show_menu)

        # Shortcuts
        entry.bind("<Control-a>", lambda e: (entry.select_range(0, "end"), "break"))
        entry.bind("<Control-A>", lambda e: (entry.select_range(0, "end"), "break"))

    def setup_ui(self):
        self.left_panel = tk.Frame(
            self.root,
            bg="white",
            width=380,
            padx=30,
            pady=30,
            highlightthickness=1,
            highlightbackground="#dee2e6",
        )
        self.left_panel.pack(side="left", fill="y")
        self.left_panel.pack_propagate(False)

        self.right_panel = tk.Frame(self.root, bg="#f8f9fa", padx=25, pady=25)
        self.right_panel.pack(side="right", fill="both", expand=True)

        tk.Label(
            self.left_panel,
            text="Barcode Studio",
            font=("Leelawadee UI", 22, "bold"),
            bg="white",
            fg="#0d6efd",
        ).pack(anchor="w")

        tk.Label(
            self.left_panel,
            text="รองรับเฉพาะ A-Z, a-z, 0-9 และเครื่องหมาย - (ตัวอย่าง: ABC-12345)",
            font=("Leelawadee UI", 10),
            bg="white",
            fg="#6c757d",
            wraplength=320,
            justify="left",
        ).pack(anchor="w", pady=(0, 25))

        for i in range(5):
            frame = tk.Frame(self.left_panel, bg="white", pady=5)
            frame.pack(fill="x")

            tk.Label(
                frame,
                text=f"รายการที่ {i+1}",
                font=("Leelawadee UI", 9, "bold"),
                bg="white",
            ).pack(anchor="w")

            entry = tk.Entry(
                frame,
                font=("Consolas", 12),
                highlightthickness=1,
                highlightbackground="#ced4da",
                highlightcolor="#0d6efd",
            )
            entry.pack(fill="x", ipady=10, pady=(4, 2))

            self.add_context_menu(entry)

            if i == 0:
                entry.insert(0, "ABC-12345")

            self.inputs.append(entry)

        tk.Button(
            self.left_panel,
            text="สร้างบาร์โค้ด",
            command=self.generate_barcodes,
            bg="#0d6efd",
            fg="white",
            font=("Leelawadee UI", 12, "bold"),
            bd=0,
        ).pack(fill="x", pady=25, ipady=12)

        self.canvas = tk.Canvas(self.right_panel, bg="#f8f9fa", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.right_panel, orient="vertical", command=self.canvas.yview)

        self.scrollable_frame = tk.Frame(self.canvas, bg="#f8f9fa")
        self.scrollable_frame.bind(
            "<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width))

    def _render_code128_png(self, data: str) -> Image.Image:
        """Generate a PIL image for Code128 barcode in a safe temp file."""
        writer = ImageWriter()
        options = {
            "module_width": 0.25,
            "module_height": 12,
            "font_size": 8,
            "text_distance": 3,
            "quiet_zone": 2,
            "write_text": True,
            "background": "white",
        }
        if self.font_path:
            options["font_path"] = self.font_path

        barcode_obj = Code128(data, writer=writer)

        # Use a temp base name; python-barcode adds ".png" itself.
        fd, base = tempfile.mkstemp(prefix="barcode_", suffix="")
        os.close(fd)
        try:
            barcode_obj.save(base, options)  # creates base + ".png"
            img_path = base + ".png"
            img = Image.open(img_path)
            img.load()
            return img
        finally:
            # Cleanup both potential files
            try:
                if os.path.exists(base + ".png"):
                    os.remove(base + ".png")
            except Exception:
                pass
            try:
                if os.path.exists(base):
                    os.remove(base)
            except Exception:
                pass

    def generate_barcodes(self):
        # Clear old widgets
        for w in self.scrollable_frame.winfo_children():
            w.destroy()

        self.generated_images.clear()
        has_data = False

        for i, entry in enumerate(self.inputs):
            data = entry.get().strip()
            if not data:
                continue

            has_data = True

            try:
                if not is_allowed_text(data):
                    raise ValueError("กรุณาใส่เฉพาะ A-Z, a-z, 0-9 และ - เท่านั้น")

                img = self._render_code128_png(data)

                # Resize to fit panel nicely
                max_width = 420
                if img.width > max_width:
                    ratio = max_width / img.width
                    img = img.resize((max_width, int(img.height * ratio)), Image.LANCZOS)

                tk_img = ImageTk.PhotoImage(img)
                self.generated_images.append(tk_img)

                card = tk.Frame(
                    self.scrollable_frame,
                    bg="white",
                    padx=20,
                    pady=20,
                    highlightthickness=1,
                    highlightbackground="#dee2e6",
                )
                card.pack(fill="x", pady=8, padx=10)

                tk.Label(
                    card,
                    text=f"Item {i+1}: {data}",
                    font=("Consolas", 11, "bold"),
                    bg="white",
                ).pack(anchor="w")

                tk.Label(card, image=tk_img, bg="white").pack(pady=(10, 0))

            except Exception as e:
                messagebox.showerror("Error", f"ช่อง {i+1}: {e}")

        if not has_data:
            messagebox.showwarning("แจ้งเตือน", "กรอกข้อมูลก่อน แล้วค่อยกดสร้างบาร์โค้ดนะ")


if __name__ == "__main__":
    root = tk.Tk()
    app = BarcodeApp(root)
    root.mainloop()
