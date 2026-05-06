import tkinter as tk
from tkinter import ttk, messagebox
from barcode.codex import Code128
from barcode.writer import ImageWriter
from PIL import Image, ImageTk
import os
import platform

def get_reliable_font():
    system = platform.system()
    if system == "Windows":
        paths = [
            "C:/Windows/Fonts/tahoma.ttf",
            "C:/Windows/Fonts/arial.ttf"
        ]
    elif system == "Darwin":
        paths = [
            "/Library/Fonts/Arial.ttf"
        ]
    else:
        paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        ]

    for p in paths:
        if os.path.exists(p):
            return p
    return None


class BarcodeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Barcode Studio Pro")
        self.root.geometry("1000x750")
        self.root.configure(bg="#f8f9fa")

        self.font_path = get_reliable_font()
        self.inputs = []
        self.generated_images = []

        self.setup_ui()

    # ---------- เมนูคลิกขวาสำหรับ Entry ----------
    def add_context_menu(self, entry):
        menu = tk.Menu(entry, tearoff=0)
        menu.add_command(label="Cut", command=lambda: entry.event_generate("<<Cut>>"))
        menu.add_command(label="Copy", command=lambda: entry.event_generate("<<Copy>>"))
        menu.add_command(label="Paste", command=lambda: entry.event_generate("<<Paste>>"))
        menu.add_separator()
        menu.add_command(label="Select All", command=lambda: entry.select_range(0, 'end'))

        entry.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

        # คีย์ลัด
        entry.bind("<Control-a>", lambda e: entry.select_range(0, 'end'))
        entry.bind("<Control-A>", lambda e: entry.select_range(0, 'end'))

    def setup_ui(self):
        self.left_panel = tk.Frame(
            self.root,
            bg="white",
            width=380,
            padx=30,
            pady=30,
            highlightthickness=1,
            highlightbackground="#dee2e6"
        )
        self.left_panel.pack(side="left", fill="y")
        self.left_panel.pack_propagate(False)

        self.right_panel = tk.Frame(
            self.root,
            bg="#f8f9fa",
            padx=25,
            pady=25
        )
        self.right_panel.pack(side="right", fill="both", expand=True)

        tk.Label(
            self.left_panel,
            text="Barcode Studio",
            font=("Leelawadee UI", 22, "bold"),
            bg="white",
            fg="#0d6efd"
        ).pack(anchor="w")

        tk.Label(
            self.left_panel,
            text="กูบอกว่าตัวเลข และ ภาษาอังกฤษ เท่านั้นมึงอ่านดิไอ้โง่",
            font=("Leelawadee UI", 10),
            bg="white",
            fg="#6c757d"
        ).pack(anchor="w", pady=(0, 25))

        for i in range(5):
            frame = tk.Frame(self.left_panel, bg="white", pady=5)
            frame.pack(fill="x")

            tk.Label(
                frame,
                text=f"รายการที่ {i+1}",
                font=("Leelawadee UI", 9, "bold"),
                bg="white"
            ).pack(anchor="w")

            entry = tk.Entry(
                frame,
                font=("Consolas", 12),
                highlightthickness=1,
                highlightbackground="#ced4da",
                highlightcolor="#0d6efd"
            )
            entry.pack(fill="x", ipady=10, pady=(4, 2))

            self.add_context_menu(entry)  # ⭐ เพิ่ม copy / paste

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
            bd=0
        ).pack(fill="x", pady=25, ipady=12)

        self.canvas = tk.Canvas(self.right_panel, bg="#f8f9fa", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.right_panel, orient="vertical", command=self.canvas.yview)

        self.scrollable_frame = tk.Frame(self.canvas, bg="#f8f9fa")
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width)
        )

    def generate_barcodes(self):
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
                if any(ord(c) > 127 for c in data):
                    raise ValueError("ใส่แค่ตัวเลขและภาษาอังกฤษนะจ้ะจุ้มมั้ววว")

                writer = ImageWriter()
                options = {
                    "module_width": 0.25,
                    "module_height": 12,
                    "font_size": 8,
                    "text_distance": 3,
                    "quiet_zone": 2,
                    "write_text": True,
                    "background": "white"
                }

                if self.font_path:
                    options["font_path"] = self.font_path

                barcode_obj = Code128(data, writer=writer)
                filename = f"_tmp_barcode_{i}"
                barcode_obj.save(filename, options)

                img = Image.open(filename + ".png")

                max_width = 420
                if img.width > max_width:
                    ratio = max_width / img.width
                    img = img.resize(
                        (max_width, int(img.height * ratio)),
                        Image.LANCZOS
                    )

                tk_img = ImageTk.PhotoImage(img)
                self.generated_images.append(tk_img)

                card = tk.Frame(
                    self.scrollable_frame,
                    bg="white",
                    padx=20,
                    pady=20,
                    highlightthickness=1,
                    highlightbackground="#dee2e6"
                )
                card.pack(fill="x", pady=8, padx=10)

                tk.Label(
                    card,
                    text=f"Item {i+1}: {data}",
                    font=("Consolas", 11, "bold"),
                    bg="white"
                ).pack(anchor="w")

                tk.Label(card, image=tk_img, bg="white").pack(pady=(10, 0))

                os.remove(filename + ".png")

            except Exception as e:
                messagebox.showerror("Error", f"ช่อง {i+1}: {e}")

        if not has_data:
            messagebox.showwarning("แจ้งเตือน", "กรอกข้อมูลก่อนน่องบ้าว")


if __name__ == "__main__":
    root = tk.Tk()
    app = BarcodeApp(root)
    root.mainloop()
