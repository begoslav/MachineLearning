import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np
import os
import tensorflow as tf

# --- CESTY K SOUBORŮM ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'car_damage_cnn.h5')

# --- NAČTENÍ NEURONOVÉ SÍTĚ ---
model = None
try:
    # Načtení TensorFlow modelu
    model = tf.keras.models.load_model(MODEL_PATH)
    print(f"CNN Neuronka úspěšně načtena z: {MODEL_PATH}")
except Exception as e:
    print(f"Chyba při načítání modelu: {e}")

class CarApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Predictor cen - CNN Edition")
        self.root.geometry("500x800")
        self.root.configure(bg="#f8f9fa")

        # --- UI PRVKY ---
        tk.Label(root, text="AI Predictor cen", font=("Arial", 22, "bold"), bg="#f8f9fa", fg="#2c3e50").pack(pady=20)
        
        # Rámeček pro vstupy
        input_frame = tk.Frame(root, bg="#f8f9fa")
        input_frame.pack(pady=10)

        tk.Label(input_frame, text="Značka a model:", bg="#f8f9fa").grid(row=0, column=0, sticky="w", pady=2)
        self.znacka = tk.Entry(input_frame, width=25); self.znacka.grid(row=0, column=1, pady=5, padx=5)
        self.znacka.insert(0, "Škoda Octavia")

        tk.Label(input_frame, text="Rok výroby:", bg="#f8f9fa").grid(row=1, column=0, sticky="w", pady=2)
        self.rok = tk.Entry(input_frame, width=25); self.rok.grid(row=1, column=1, pady=5, padx=5)
        self.rok.insert(0, "2018")

        tk.Label(input_frame, text="Najeté KM:", bg="#f8f9fa").grid(row=2, column=0, sticky="w", pady=2)
        self.km = tk.Entry(input_frame, width=25); self.km.grid(row=2, column=1, pady=5, padx=5)
        self.km.insert(0, "150000")

        # Tlačítko na analýzu
        self.btn_photo = tk.Button(root, text="NAHRÁT FOTKU A ANALYZOVAT", font=("Arial", 11, "bold"), 
                                   command=self.load_and_analyze, bg="#3498db", fg="white", 
                                   padx=20, pady=12, bd=0, cursor="hand2")
        self.btn_photo.pack(pady=20)

        # Místo pro náhled fotky
        self.panel = tk.Label(root, bg="#dee2e6", width=40, height=15)
        self.panel.pack(pady=10)

        # Výsledek
        self.result_label = tk.Label(root, text="Čekám na nahrání fotky...", font=("Arial", 12), bg="#f8f9fa", fg="#6c757d")
        self.result_label.pack(pady=25)

    def load_and_analyze(self):
        if model is None:
            messagebox.showerror("Chyba", "Model car_damage_cnn.h5 nebyl nalezen!")
            return

        file_path = filedialog.askopenfilename(filetypes=[("Obrázky", "*.jpg *.jpeg *.png")])
        if not file_path:
            return

        # 1. Zobrazení náhledu
        try:
            img_pil = Image.open(file_path)
            img_display = img_pil.copy()
            img_display.thumbnail((300, 300))
            img_tk = ImageTk.PhotoImage(img_display)
            self.panel.configure(image=img_tk, width=300, height=300)
            self.panel.image = img_tk
        except Exception as e:
            messagebox.showerror("Chyba", f"Obrázek nelze otevřít: {e}")
            return

        # 2. AI ANALÝZA
        try:
            # Načtení přes buffer
            with open(file_path, 'rb') as f:
                img_data = f.read()
            nparr = np.frombuffer(img_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            resized = cv2.resize(image_rgb, (128, 128))
            final_img = np.expand_dims(resized / 255.0, axis=0)

            prediction_prob = model.predict(final_img)[0][0]
        except Exception as e:
            messagebox.showerror("Chyba AI", f"Analýza selhala: {e}")
            return

        # 3. VÝPOČET CENY
        try:
            r = int(self.rok.get())
            k = int(self.km.get())
            
            zakladni_cena_noveho = 550000
            vek = 2026 - r
            
            koef_stari = 0.85 ** vek
            koef_km = max(0.8, 1 - (k / 1000000)) 
            
            cena_zaklad = zakladni_cena_noveho * koef_stari * koef_km
            
            if prediction_prob > 0.5:
                stav = "HAVAROVANÉ / POŠKOZENÉ"
                istota = prediction_prob * 100
                finalni_cena = cena_zaklad * 0.40 
                barva = "#e74c3c"
            else:
                stav = "V POŘÁDKU"
                istota = (1 - prediction_prob) * 100
                finalni_cena = cena_zaklad
                barva = "#27ae60"

            # Formátování výstupu
            self.result_label.config(
                text=f"AI Detekce: {stav} ({istota:.1f}% jistota)\n\n"
                     f"Odhadovaná tržní cena:\n{max(5000, int(finalni_cena)):,} Kč".replace(',', ' '),
                fg=barva,
                font=("Arial", 14, "bold")
            )
        except ValueError:
            messagebox.showwarning("Vstup", "Zadejte prosím platná čísla pro rok a kilometry.")

if __name__ == "__main__":
    root = tk.Tk()
    app = CarApp(root)
    root.mainloop()