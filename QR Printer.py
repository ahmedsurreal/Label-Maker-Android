import qrcode
from PIL import Image, ImageDraw, ImageFont
import os

def make_label(text, out_path):
    qr = qrcode.QRCode(box_size=10, border=2)
    qr.add_data(text)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    # Overlay "BG"
    draw = ImageDraw.Draw(qr_img)
    font = ImageFont.truetype("arialbd.ttf", 40)
    bbox = draw.textbbox((0,0), "BG", font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (qr_img.width - w) // 2
    y = (qr_img.height - h) // 2
    draw.rectangle([x-5, y-5, x+w+5, y+h+5], fill="white")
    draw.text((x, y), "BG", fill="black", font=font)

    # Add text below QR
    font_small = ImageFont.truetype("arial.ttf", 20)
    bbox2 = draw.textbbox((0,0), text, font=font_small)
    text_w, text_h = bbox2[2] - bbox2[0], bbox2[3] - bbox2[1]

    new_img = Image.new("RGB", (qr_img.width, qr_img.height + 40), "white")
    new_img.paste(qr_img, (0,0))
    draw2 = ImageDraw.Draw(new_img)
    draw2.text(((new_img.width - text_w) // 2, qr_img.height + 5),
               text, fill="black", font=font_small)

    new_img.save(out_path)

def process_file(file_path):
    if not os.path.exists(file_path):
        print("❌ File not found!")
        return None

    out_dir = os.path.join(os.path.dirname(file_path), "labels")
    os.makedirs(out_dir, exist_ok=True)

    with open(file_path, "r") as f:
        for i, line in enumerate(f):
            text = line.strip()[:20]
            if text:
                out_path = os.path.join(out_dir, f"label_{i+1}.png")
                make_label(text, out_path)

    return out_dir

def run_console():
    file_path = input("Enter the full path to your .txt file: ").strip()
    out_dir = process_file(file_path)
    if out_dir:
        print(f"✅ Labels saved to {out_dir}")

def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox

    def select_file():
        file_path = filedialog.askopenfilename(filetypes=[("Text files","*.txt")])
        if not file_path:
            return
        out_dir = process_file(file_path)
        if out_dir:
            messagebox.showinfo("Done", f"✅ Labels saved to:\n{out_dir}")

    root = tk.Tk()
    root.title("QR Label Generator")
    root.geometry("300x150")

    lbl = tk.Label(root, text="Generate QR Labels", font=("Arial", 14))
    lbl.pack(pady=10)

    btn = tk.Button(root, text="Select TXT File", command=select_file, font=("Arial", 12))
    btn.pack(pady=20)

    root.mainloop()

if __name__ == "__main__":
    try:
        import tkinter  # test availability
        run_gui()
    except ImportError:
        print("⚠️ Tkinter not available. Falling back to console mode.")
        run_console()