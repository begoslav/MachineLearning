import cloudscraper
from bs4 import BeautifulSoup
import pandas as pd
import os
import time
import urllib.request
import re

# SEZNAM
KEYWORDS = [
    'skoda', 'volkswagen', 'ford', 'bmw', 'audi', 'mercedes', 'peugeot', 'renault', 
    'hyundai', 'opel', 'fiat', 'citroen', 'mazda', 'honda', 'nissan', 'kia', 
    'toyota', 'seat', 'suzuki', 'volvo', 'mitsubishi', 'subaru', 'alfa', 'dacia', 'auto'
]

TARGET_PER_SIDE = 900
DATA_DIR = "data_fotky"
CSV_FILE = "dataset_final_1500.csv"

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

data_list = []
videne_nadpisy = set()
scraper = cloudscraper.create_scraper(browser={'browser': 'chrome', 'platform': 'windows', 'desktop': True})

def crawl_side(is_damaged):
    count = 0
    stav_label = 1 if is_damaged else 0
    kategorie = "havarovana" if is_damaged else "osobni"
    nazev_prefix = "poskozene" if is_damaged else "zdrave"
    
    print(f"\nSTART SBĚRU: {'HAVAROVANÁ' if is_damaged else 'ZDRAVÁ'} (Cíl: {TARGET_PER_SIDE})")
    
    for kw in KEYWORDS:
        if count >= TARGET_PER_SIDE: break
        
        print(f"  -> Hledám: {kw}...")
        page = 0
        
        for _ in range(10): 
            if count >= TARGET_PER_SIDE: break
            url = f"https://auto.bazos.cz/{kategorie}/{page * 20}/?hledat={kw}" if page > 0 else f"https://auto.bazos.cz/{kategorie}/?hledat={kw}"
            
            try:
                response = scraper.get(url, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')
                inzeraty = soup.find_all('div', class_='inzeraty')
                
                if not inzeraty: break
                
                for inz in inzeraty:
                    if count >= TARGET_PER_SIDE: break
                    
                    try:
                        title_elem = inz.find('h2')
                        title = title_elem.text.strip()
                        
                        # FILTR UNIKÁTNOSTI
                        if title in videne_nadpisy: continue
                        
                        # CENA
                        price_elem = inz.find('div', class_='inzeratycena')
                        price_text = price_elem.text.replace(' ', '').replace('Kč', '').replace('€', '').replace('Vtextu', '0').replace('Dohodou', '0')
                        price = int(price_text) if price_text.isdigit() else 0
                        if price < 5000: continue
                        
                        # FOTKA
                        img_tag = inz.find('img')
                        if not img_tag: continue
                        img_url = img_tag.get('src', '')
                        if img_url.startswith('/'): img_url = "https://auto.bazos.cz" + img_url
                        
                        # STÁHNUTÍ
                        img_name = f"{nazev_prefix}_{len(data_list)}.jpg"
                        urllib.request.urlretrieve(img_url, os.path.join(DATA_DIR, img_name))
                        
                        # Ostatní data
                        match_rok = re.search(r'\b(19\d{2}|20[0-2]\d)\b', title)
                        rok = int(match_rok.group(1)) if match_rok else 0
                        loc = inz.find('div', class_='inzeratylok').text.strip() if inz.find('div', class_='inzeratylok') else ""
                        desc_len = len(inz.find('div', class_='popis').text.strip()) if inz.find('div', class_='popis') else 0

                        data_list.append({
                            "soubor": img_name,
                            "nadpis": title,
                            "cena": price,
                            "rok_vyroby": rok,
                            "psc": loc,
                            "delka_popisu": desc_len,
                            "stav_poskozeni": stav_label
                        })
                        
                        videne_nadpisy.add(title)
                        count += 1
                        
                    except: continue
                
                page += 1
                time.sleep(0.3)
            except: break
            
    print(f"Hotovo pro tuto stranu. Nasbíráno: {count}")

# HLAVNÍ SPUŠTĚNÍ
crawl_side(is_damaged=True)
crawl_side(is_damaged=False)

df = pd.DataFrame(data_list)
df.to_csv(CSV_FILE, index=False, encoding='utf-8-sig')
print(f"\nFINÁLNÍ ÚSPĚCH! Dataset má {len(df)} UNIKÁTNÍCH záznamů.")