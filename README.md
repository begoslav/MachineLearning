# NÁZEV PROJEKTU: AI Predictor cen vozidel

## POPIS PROJEKTU

Tato aplikace slouží k inteligentnímu odhadu tržní ceny ojetých vozidel. Na rozdíl od běžných kalkulaček systém využívá počítačové vidění (Computer Vision) k analýze reálného vizuálního stavu vozidla z fotografie.

Projekt využívá hybridní architekturu:

- **Analytický modul**: Výpočet základní tabulkové ceny na základě stáří a nájezdu kilometrů pomocí exponenciální amortizace.
- **AI modul (Neuronová síť)**: Konvoluční neuronová síť (CNN), která z obrazu detekuje známky poškození (deformace, praskliny, korozi) a následně koriguje výslednou cenu.

## TECHNICKÁ SPECIFIKACE

- **Jazyk**: Python 3.11 / 3.12
- **AI Framework**: TensorFlow / Keras
- **Architektura**: CNN (Convolutional Neural Network)
- **Dataset**: 1 800 snímků (třídy: Zdravé / Havarované)
- **Preprocessing**: RGB normalizace, rozlišení 128x128 px
- **GUI**: Tkinter (Desktopová aplikace)

## JAK APLIKACI SPUSTIT

### 1. Standardní spuštění (Vlastní PC)

Pro spuštění je vyžadován Python 3.11 nebo 3.12. Instalaci knihoven a spuštění provedete příkazy:

```bash
pip install tensorflow opencv-python pillow numpy
python app.py
```

### 2. Spuštění na školním PC (Bez instalace)

Vzhledem k omezeným právům na školních stanicích je doporučeno použít přiložený spouštěcí skript `START_PREDICTOR.bat`, který se pokusí nainstalovat knihovny do lokálního profilu uživatele (`--user`). V případě absence internetu či blokace instalace je projekt připraven pro běh z portable verze Pythonu (WinPython) umístěné na externím disku.

## DETAILY MODELU (DEEP LEARNING)

Model využívá hierarchii konvolučních filtrů pro automatickou extrakci prostorových rysů poškození.

- **Conv2D & MaxPooling**: Detekce hran a zjednodušení obrazu.
- **Dropout (0.5)**: Ochrana proti přeučení modelu (overfitting).
- **Dense (Sigmoid)**: Finální binární klasifikace stavu vozidla.

### Dosažená přesnost (Accuracy):

- Tréninková data: ~96 %
- Validační data: ~72 %

## LOGIKA ODHADU CENY

Výsledná cena není "hádána" náhodně, ale vychází z ekonomického modelu:

$$\text{Cena} = (\text{Základní\_cena} \cdot 0.85^{\text{Věk}} - \text{Najeté\_km} \cdot 0.8) \cdot \text{AI\_Koeficient}$$

- **Věk**: Počítán k aktuálnímu roku 2026.
- **Odpis za km**: Srážka 0,80 Kč za každý 1 km.
- **AI Koeficient**: Pokud neuronová síť detekuje poškození s jistotou > 50 %, dochází k automatické srážce 55 % z tržní hodnoty.
