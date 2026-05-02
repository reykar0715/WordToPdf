import tkinter as tk
from PIL import Image, ImageTk, ImageDraw, ImageFont
from tkinter import filedialog, messagebox
import os
import sys
import time
import tempfile
import sys
import os

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # exe içi
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

try:
    from docx2pdf import convert
except ImportError:
    convert = None

# ─── Resource path (exe içinde de çalışır) ───────────────────────────────────
def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

# ─── Siyah arka planı sil ───────────────────────────────────────────────────
def make_transparent(input_path, output_path):
    img = Image.open(input_path).convert("RGBA")
    new_data = []
    for r, g, b, a in img.getdata():
        if r < 60 and g < 60 and b < 60:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append((r, g, b, a))
    img.putdata(new_data)
    img.save(output_path, "PNG")

# ─── Dönüştürme fonksiyonları ────────────────────────────────────────────────
def dosya_sec_ve_cevir():
    dosya = filedialog.askopenfilename(filetypes=[("Word Files", "*.docx")])
    if dosya:
        kayit_yolu = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            initialfile=os.path.basename(dosya).replace(".docx", ".pdf")
        )
        if kayit_yolu:
            try:
                if convert is None:
                    messagebox.showerror("Hata", "docx2pdf yüklü değil!\npip install docx2pdf")
                    return
                status_label.config(text="Dönüştürülüyor...")
                app.update()
                convert(dosya, kayit_yolu)
                set_progress(100)
                status_label.config(text="✅ Tamamlandı!")
                messagebox.showinfo("Başarılı", "PDF oluşturuldu!")
            except Exception as e:
                messagebox.showerror("Hata", str(e))

def klasor_sec_ve_cevir():
    klasor = filedialog.askdirectory()
    if klasor:
        try:
            if convert is None:
                messagebox.showerror("Hata", "docx2pdf yüklü değil!\npip install docx2pdf")
                return
            dosyalar = [f for f in os.listdir(klasor) if f.endswith(".docx")]
            toplam = len(dosyalar)
            sayac = 0
            for dosya in dosyalar:
                tam_yol = os.path.join(klasor, dosya)
                convert(tam_yol)
                sayac += 1
                set_progress(int((sayac / toplam) * 100))
                status_label.config(text=f"{sayac}/{toplam} dönüştürüldü")
                app.update()
                time.sleep(0.2)
            status_label.config(text="✅ Hepsi tamamlandı!")
            messagebox.showinfo("Tamamlandı", "Tüm dosyalar dönüştürüldü!")
        except Exception as e:
            messagebox.showerror("Hata", str(e))

# ─── Progress bar ────────────────────────────────────────────────────────────
BAR_W   = 400
BAR_H   = 24
HEART_W = 1

def set_progress(pct):
    pct = max(0, min(100, pct))
    fill_w = int(BAR_W * pct / 100)
    bar_canvas.delete("fill")
    if fill_w > 0:
        bar_canvas.create_rectangle(
            0, HEART_W // 2,
            fill_w, HEART_W // 2 + BAR_H,
            fill="#F7C5E9", outline="", tags="fill"
        )
    heart_x = max(0, min(BAR_W - HEART_W, fill_w - HEART_W // 2))
    bar_canvas.coords("heart", heart_x, 0)

# ════════════════════════════════════════════════════════════════════════════
#  PENCERE
# ════════════════════════════════════════════════════════════════════════════
WIN_W, WIN_H = 800, 500
app = tk.Tk()
app.title("Word → PDF")
app.geometry(f"{WIN_W}x{WIN_H}")
app.resizable(False, False)

# ─── Arka plan ───────────────────────────────────────────────────────────────
bg_image = Image.open(resource_path("background.jpg")).resize((WIN_W, WIN_H))
bg_photo = ImageTk.PhotoImage(bg_image)
bg_label = tk.Label(app, image=bg_photo)
bg_label.place(x=0, y=0, relwidth=1, relheight=1)

# ─── Kanatlar ────────────────────────────────────────────────────────────────
WING_W, WING_H = 700, 460

wings_clean_path = os.path.join(tempfile.gettempdir(), "wings_clean.png")
make_transparent(resource_path("wings.png"), wings_clean_path)
wings_pil = Image.open(wings_clean_path).convert("RGBA").resize((WING_W, WING_H), Image.LANCZOS)

# PIL ile text yaz
draw = ImageDraw.Draw(wings_pil)
try:
    font_title = ImageFont.truetype(r"C:\Windows\Fonts\comic.ttf", 32)
    font_btn   = ImageFont.truetype(r"C:\Windows\Fonts\comic.ttf", 16)
except:
    font_title = ImageFont.load_default()
    font_btn   = ImageFont.load_default()

draw.text((WING_W // 2, 18), "Word -> PDF",
          font=font_title, fill="white", anchor="mt",
          stroke_width=2, stroke_fill="#c9a0dc")

draw.text((WING_W // 4 + 40, WING_H // 2 + 7), "Tek Dosya",
          font=font_btn, fill="white", anchor="mm",
          stroke_width=1, stroke_fill="#c9a0dc")

draw.multiline_text((WING_W * 3 // 4 - 20, WING_H // 2 + 5), "Klasör\n(Çoklu Seçim)",
                     font=font_btn, fill="white", anchor="mm",
                     align="center", stroke_width=1, stroke_fill="#c9a0dc")
wing_x = (WIN_W - WING_W) // 2
wing_y = (WIN_H - WING_H) // 2

bg_region = bg_image.crop((wing_x, wing_y, wing_x + WING_W, wing_y + WING_H)).convert("RGBA")
composite = Image.alpha_composite(bg_region, wings_pil)
wings_img = ImageTk.PhotoImage(composite)

wings_label = tk.Label(app, image=wings_img, bd=0, highlightthickness=0)
wings_label.place(x=wing_x, y=wing_y)

def kanat_tiklandi(event):
    if event.x < WING_W // 2:
        dosya_sec_ve_cevir()
    else:
        klasor_sec_ve_cevir()

wings_label.bind("<Button-1>", kanat_tiklandi)

# ─── Custom progress bar (canvas) ────────────────────────────────────────────
heart_pil = Image.open(resource_path("kalp.png")).resize((HEART_W, HEART_W), Image.LANCZOS).convert("RGBA")
heart_img = ImageTk.PhotoImage(heart_pil)

bar_canvas = tk.Canvas(app,
                        width=BAR_W,
                        height=HEART_W // 2 + BAR_H + 4,
                        bd=0, highlightthickness=0,
                        bg="white")
bar_canvas.place(relx=0.5, rely=0.82, anchor="center")

bar_canvas.create_rectangle(
    0, HEART_W // 2,
    BAR_W, HEART_W // 2 + BAR_H,
    outline="#d0a0c8", width=2
)

bar_canvas.create_image(0, 0, anchor="nw", image=heart_img, tags="heart")

# ─── Durum etiketi ───────────────────────────────────────────────────────────
status_label = tk.Label(app, text="Hazır", fg="white", bg="#F7C5E9",
                         font=("Comic Sans MS", 10))
status_label.place(relx=0.5, rely=0.93, anchor="center")

# ─── Başlangıç ───────────────────────────────────────────────────────────────
set_progress(0)

app.mainloop()