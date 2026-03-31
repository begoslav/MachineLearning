import cloudscraper
from bs4 import BeautifulSoup
import pandas as pd
import os
import time
import urllib.request
import re

CSV_FILE = "dataset_final_1500.csv"
DATA_DIR = "data_fotky"
TARGET_HEALTHY = 900 

SECTIONS = ['skoda', 'volkswagen', 'ford', 'bmw', 'audi', 'hyundai', 'kia', 'peugeot', 'renault', 'mercedes']

if os.path.exists(CSV_FILE):
    df_old = pd.read_csv(CSV_FILE)
    data_list = df_old.to_dict('records')
    videne_nadpisy = set(df_old['nadpis'].tolist())
    current_healthy = sum(1 for d in data_list if d['stav_poskozeni'] == 0)
    print(f"V datasetu je celkem {len(data_list)} aut. Z toho ZDRAVÝCH: {current_healthy}")
else:
    print("Soubor nenalezen!")
    exit()

scraper = cloudscraper.create_scraper(browser={'browser': 'chrome', 'platform': 'windows', 'desktop': True})

print(f"\n START AGRESIVNÍHO DOPLŇOVÁNÍ PŘES SEKCE ZNAČEK")

for brand in SECTIONS:
    if current_healthy >= TARGET_HEALTHY: break
    
    print(f"\n---> Lezu do sekce: {brand.upper()}")
    page = 0
    
    for _ in range(15):
        if current_healthy >= TARGET_HEALTHY: break
        
        url = f"https://auto.bazos.cz/{brand}/{page * 20}/" if page > 0 else f"https://auto.bazos.cz/{brand}/"
        
        try:
            time.sleep(1)
            response = scraper.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            inzeraty = soup.find_all('div', class_='inzeraty')
            
            if not inzeraty: 
                print(f"Sekce {brand} se zdá prázdná nebo nás blokují.")
                break
            
            for inz in inzeraty:
                if current_healthy >= TARGET_HEALTHY: break
                
                try:
                    title = inz.find('h2').text.strip()
                    if title in videne_nadpisy: continue
                    
                    price_text = inz.find('div', class_='inzeratycena').text.replace(' ', '').replace('Kč', '').replace('€', '').replace('Vtextu', '0').replace('Dohodou', '0')
                    price = int(price_text) if price_text.isdigit() else 0
                    if price < 30000: continue
                    
                    img_tag = inz.find('img')
                    if not img_tag: continue
                    img_url = img_tag.get('src', '')
                    if img_url.startswith('/'): img_url = "https://auto.bazos.cz" + img_url
                    
                    img_name = f"zdrave_final_{len(data_list)}.jpg"
                    urllib.request.urlretrieve(img_url, os.path.join(DATA_DIR, img_name))
                    
                    match_rok = re.search(r'\b(19\d{2}|20[0-2]\d)\b', title)
                    rok = int(match_rok.group(1)) if match_rok else 0
                    
                    data_list.append({
                        "soubor": img_name,
                        "nadpis": title,
                        "cena": price,
                        "rok_vyroby": rok,
                        "psc": inz.find('div', class_='inzeratylok').text.strip() if inz.find('div', class_='inzeratylok') else "",
                        "delka_popisu": len(inz.find('div', class_='popis').text.strip()) if inz.find('div', class_='popis') else 0,
                        "stav_poskozeni": 0
                    })
                    videne_nadpisy.add(title)
                    current_healthy += 1
                    
                    if current_healthy % 20 == 0:
                        print(f"Máme {current_healthy} / {TARGET_HEALTHY} zdravých aut...")
                        
                except: continue
            page += 1
        except: break

df_final = pd.DataFrame(data_list)
df_final.to_csv(CSV_FILE, index=False, encoding='utf-8-sig')
print(f"\nHOTOVO! Celkový počet unikátů v datasetu: {len(df_final)}")
print(f"Poměr: {sum(1 for d in data_list if d['stav_poskozeni'] == 1)} Havarovaných / {sum(1 for d in data_list if d['stav_poskozeni'] == 0)} Zdravých")