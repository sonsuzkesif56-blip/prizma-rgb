import os
import sys
import tkinter as tk
from tkinter import colorchooser

from openrgb import OpenRGBClient
from openrgb.utils import RGBColor, DeviceType

# --- Tema: koyu, kalın yazı, sarı vurgu ---
SARI = "#fcaf17"
ARKA = "#0a0a0a"
PANEL = "#171717"
HOVER = "#2a2a2a"
CIZGI = "#2a2a2a"
YAZI = "#f2f2f2"
SOLUK = "#7d7d7d"
YESIL = "#3ddc84"
KIRMIZI = "#e5483b"
FONT = "Impact"  # Windows'ta var

HAZIR_RENKLER = ["#ff1e1e", "#ff7a00", "#fcaf17", "#3ddc84", "#00d9ff",
                 "#2f6bff", "#9b30ff", "#ff2fa0", "#ffffff"]

AYGITLAR = ["KLAVYE", "FARE"]

MOD_ADLARI = {
    "direct": "DOĞRUDAN", "static": "SABİT", "custom": "ÖZEL", "off": "KAPALI",
    "breathing": "NEFES", "breath": "NEFES", "pulse": "NABIZ",
    "spectrum cycle": "SPEKTRUM DÖNGÜSÜ", "spectrum": "SPEKTRUM",
    "color cycle": "RENK DÖNGÜSÜ", "cycle": "DÖNGÜ",
    "rainbow": "GÖKKUŞAĞI", "rainbow wave": "GÖKKUŞAĞI DALGASI",
    "wave": "DALGA", "color wave": "RENK DALGASI",
    "reactive": "TEPKİSEL", "ripple": "DALGACIK",
    "raindrop": "YAĞMUR DAMLASI", "rain": "YAĞMUR",
    "neon": "NEON", "flashing": "YANIP SÖNEN", "blink": "YANIP SÖNME",
    "fade": "SOLMA", "star": "YILDIZ", "stars": "YILDIZLAR",
    "starry night": "YILDIZLI GECE", "snake": "YILAN", "radar": "RADAR",
    "lightning": "ŞİMŞEK", "tornado": "KASIRGA", "aurora": "AURORA",
    "fire": "ATEŞ", "fireworks": "HAVAİ FİŞEK", "scan": "TARAMA",
    "gradient": "GEÇİŞ", "marquee": "KAYAN IŞIK", "music": "MÜZİK",
    "stream": "AKIŞ", "flow": "AKIŞ", "random": "RASTGELE",
    "twinkle": "PIRIL PIRIL", "sparkle": "PARILTI", "ocean": "OKYANUS",
    "comet": "KUYRUKLUYILDIZ",
}


def tr_ad(isim):
    """İngilizce mod adını Türkçeye çevirir (bilinmiyorsa aynen büyük harfle gösterir)."""
    return MOD_ADLARI.get(isim.strip().lower(), isim.upper())


def hex_to_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class Dugme(tk.Label):
    """Düz, köşeli, üstüne gelince renk değiştiren düğme."""

    def __init__(self, ana, metin, komut, boyut=11, **kw):
        super().__init__(ana, text=metin, font=(FONT, boyut), cursor="hand2",
                         padx=14, pady=8, **kw)
        self.komut = komut
        self.secili = False
        self.yenile()
        self.bind("<Enter>", lambda e: self.yenile(True))
        self.bind("<Leave>", lambda e: self.yenile(False))
        self.bind("<Button-1>", lambda e: self.komut())

    def yenile(self, uzerinde=False):
        if self.secili:
            self.config(bg=SARI, fg="#000000")
        else:
            self.config(bg=HOVER if uzerinde else PANEL, fg=YAZI)


class Prizma:
    def __init__(self, pencere):
        self.pencere = pencere
        pencere.title("Prizma")
        pencere.configure(bg=ARKA)
        self.ikon_koy(pencere)
        pencere.resizable(False, False)
        tk.Frame(pencere, width=700, height=1, bg=ARKA).pack()  # sabit genişlik

        # Her aygıtın (klavye, fare) kendi cihazı, modu ve rengi var
        self.aygit = {ad: {"cihaz": None, "modlar": [], "mod": None, "renk": HAZIR_RENKLER[0]}
                      for ad in AYGITLAR}
        self.aktif = AYGITLAR[0]
        self.mod_dugmeleri = {}
        self.renk_kutulari = {}
        self.sekme_dugmeleri = {}

        # Başlık
        baslik = tk.Frame(pencere, bg=ARKA)
        baslik.pack(fill="x", padx=28, pady=(24, 0))
        tk.Frame(baslik, bg=SARI, width=8).pack(side="left", fill="y")
        metin = tk.Frame(baslik, bg=ARKA)
        metin.pack(side="left", padx=14)
        tk.Label(metin, text="PRIZMA", font=(FONT, 40), fg=YAZI, bg=ARKA).pack(anchor="w")
        tk.Label(metin, text="KLAVYE & FARE IŞIK KONTROLÜ", font=(FONT, 10),
                 fg=SARI, bg=ARKA).pack(anchor="w")

        # Aygıt sekmeleri
        sekmeler = tk.Frame(pencere, bg=ARKA)
        sekmeler.pack(fill="x", padx=28, pady=(22, 0))
        for ad in AYGITLAR:
            d = Dugme(sekmeler, ad, lambda a=ad: self.aygit_sec(a), boyut=13)
            d.pack(side="left", padx=(0, 6))
            self.sekme_dugmeleri[ad] = d

        # Modlar
        self.bolum("IŞIK MODU")
        self.mod_cerceve = tk.Frame(pencere, bg=ARKA)
        self.mod_cerceve.pack(fill="x", padx=28)

        # Renk
        self.bolum("RENK")
        satir = tk.Frame(pencere, bg=ARKA)
        satir.pack(fill="x", padx=28)
        for h in HAZIR_RENKLER:
            k = tk.Frame(satir, bg=h, width=36, height=36, cursor="hand2",
                         highlightthickness=3, highlightbackground=ARKA)
            k.pack(side="left", padx=(0, 8))
            k.bind("<Button-1>", lambda e, h=h: self.renk_ata(h))
            self.renk_kutulari[h] = k
        Dugme(satir, "ÖZEL", self.renk_sec, boyut=10).pack(side="left", padx=(6, 0))
        self.hex_etiketi = tk.Label(satir, font=(FONT, 12), fg=YAZI, bg=ARKA)
        self.hex_etiketi.pack(side="right")
        self.renk_cubugu = tk.Frame(pencere, height=4, bg=HAZIR_RENKLER[0])
        self.renk_cubugu.pack(fill="x", padx=28, pady=(10, 0))

        # Alt çubuk
        alt = tk.Frame(pencere, bg=PANEL)
        alt.pack(fill="x", pady=(26, 0))
        self.nokta = tk.Canvas(alt, width=12, height=12, bg=PANEL, highlightthickness=0)
        self.nokta.pack(side="left", padx=(28, 8), pady=14)
        self.nokta_id = self.nokta.create_oval(1, 1, 11, 11, fill=KIRMIZI, outline="")
        self.durum = tk.Label(alt, text="", font=(FONT, 10), fg=YAZI, bg=PANEL,
                              anchor="w", justify="left", wraplength=420)
        self.durum.pack(side="left")
        Dugme(alt, "YENİDEN BAĞLAN", self.baglan, boyut=9).pack(side="right", padx=20, pady=8)

        self.baglan()

    # --- Arayüz yardımcıları ---
    @staticmethod
    def ikon_koy(pencere):
        """prizma.ico dosyasını pencereye ve görev çubuğuna uygular (dosya yoksa sessizce geçer)."""
        try:
            klasor = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
            pencere.iconbitmap(os.path.join(klasor, "prizma.ico"))
        except Exception:
            pass

    def bolum(self, metin):
        f = tk.Frame(self.pencere, bg=ARKA)
        f.pack(fill="x", padx=28, pady=(22, 8))
        tk.Label(f, text=metin, font=(FONT, 11), fg=SOLUK, bg=ARKA).pack(side="left")
        tk.Frame(f, bg=CIZGI, height=1).pack(side="left", fill="x", expand=True, padx=(12, 0))

    def durum_yaz(self, metin, iyi):
        self.durum.config(text=metin)
        self.nokta.itemconfig(self.nokta_id, fill=YESIL if iyi else KIRMIZI)

    def mod_alanini_temizle(self):
        for w in self.mod_cerceve.winfo_children():
            w.destroy()
        self.mod_dugmeleri = {}

    def mod_dugmelerini_kur(self, isimler):
        self.mod_alanini_temizle()
        for i, isim in enumerate(isimler):
            d = Dugme(self.mod_cerceve, tr_ad(isim), lambda n=isim: self.mod_sec(n))
            d.grid(row=i // 4, column=i % 4, padx=3, pady=3, sticky="ew")
            self.mod_dugmeleri[isim] = d
        for c in range(4):
            self.mod_cerceve.columnconfigure(c, weight=1, uniform="mod")

    def mod_sec(self, isim, gonder=True):
        self.aygit[self.aktif]["mod"] = isim
        for n, d in self.mod_dugmeleri.items():
            d.secili = (n == isim)
            d.yenile()
        if gonder:
            self.uygula()

    def renk_guncelle(self):
        renk = self.aygit[self.aktif]["renk"]
        self.renk_cubugu.config(bg=renk)
        self.hex_etiketi.config(text=renk.upper())
        for h, k in self.renk_kutulari.items():
            k.config(highlightbackground=YAZI if h == renk else ARKA)

    def renk_ata(self, h):
        self.aygit[self.aktif]["renk"] = h
        self.renk_guncelle()
        self.uygula()

    def renk_sec(self):
        secilen = colorchooser.askcolor(color=self.aygit[self.aktif]["renk"])[1]
        if secilen:
            self.renk_ata(secilen)

    def aygit_sec(self, ad):
        """Sekme değiştirir: o aygıtın modlarını ve rengini gösterir."""
        self.aktif = ad
        for a, d in self.sekme_dugmeleri.items():
            d.secili = (a == ad)
            d.yenile()
        s = self.aygit[ad]
        if s["cihaz"]:
            self.mod_dugmelerini_kur(s["modlar"])
            if s["mod"]:
                self.mod_sec(s["mod"], gonder=False)
        else:
            self.mod_alanini_temizle()
            tk.Label(self.mod_cerceve, text=f"{ad} OpenRGB'DE BULUNAMADI", font=(FONT, 11),
                     fg=KIRMIZI, bg=ARKA).pack(anchor="w", pady=6)
        self.renk_guncelle()

    # --- Aygıtlar ---
    def baglan(self):
        """OpenRGB'ye bağlanır; klavyeyi, fareyi ve onların kendi ışık modlarını bulur."""
        for s in self.aygit.values():
            s.update({"cihaz": None, "modlar": [], "mod": None})
        try:
            istemci = OpenRGBClient()
        except Exception as e:
            self.aygit_sec(self.aktif)
            self.durum_yaz(f"BAĞLI DEĞİL: {e}", False)
            return

        klavyeler = istemci.get_devices_by_type(DeviceType.KEYBOARD)
        fareler = istemci.get_devices_by_type(DeviceType.MOUSE)
        if not fareler:  # tür farklı tanınmış olabilir: isimden bul
            fareler = [d for d in istemci.devices
                       if "mouse" in d.name.lower() or "m3" in d.name.lower()]
        bulunanlar = {"KLAVYE": klavyeler, "FARE": fareler}

        parcalar = []
        for ad in AYGITLAR:
            liste = bulunanlar[ad]
            if not liste:
                parcalar.append(f"{ad}: YOK")
                continue
            s = self.aygit[ad]
            s["cihaz"] = liste[0]
            s["modlar"] = [m.name for m in liste[0].modes]
            print(f"{ad} modları:", s["modlar"])
            try:
                s["mod"] = s["modlar"][liste[0].active_mode]
            except Exception:
                s["mod"] = s["modlar"][0] if s["modlar"] else None
            parcalar.append(f"{ad}: {liste[0].name}")

        self.aygit_sec(self.aktif)
        bagli = any(s["cihaz"] for s in self.aygit.values())
        self.durum_yaz("BAĞLI  |  " + "  |  ".join(parcalar) if bagli
                       else "OpenRGB'DE KLAVYE VE FARE BULUNAMADI", bagli)

    def uygula(self):
        """Seçili modu ve rengi aktif aygıta gönderir (animasyonu aygıtın kendisi oynatır)."""
        s = self.aygit[self.aktif]
        if not s["cihaz"] or not s["mod"]:
            return
        try:
            cihaz = s["cihaz"]
            mod = next(m for m in cihaz.modes if m.name == s["mod"])
            renk = RGBColor(*hex_to_rgb(s["renk"]))
            renk_sayisi_max = getattr(mod, "colors_max", 0) or 0
            if renk_sayisi_max > 0:
                adet = max(getattr(mod, "colors_min", 1) or 1, 1)
                mod.colors = [renk] * adet
                cihaz.set_mode(mod)
            else:
                cihaz.set_mode(mod)
                if mod.name.lower() in ("direct", "static", "custom"):
                    cihaz.set_color(renk)
            self.durum_yaz(f"UYGULANDI  |  {self.aktif}  |  {tr_ad(mod.name)}", True)
        except Exception as e:
            self.durum_yaz(f"HATA: {e}", False)


if __name__ == "__main__":
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("prizma.rgb.kontrol")
    except Exception:
        pass
    kok = tk.Tk()
    Prizma(kok)
    kok.mainloop()
