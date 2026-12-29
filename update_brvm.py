import json
import os
import re
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BRVM_URLS = [
    "https://www.brvm.org/fr/cours-actions/0",
    "https://www.brvm.org/fr/cours-actions/0?page=1",
    "https://www.brvm.org/fr/marche-des-actions"
]
DATA_FILE = "data.json"

CATALOG_48 = {
    "ABJC": {"name": "SERVAIR ABIDJAN COTE D'IVOIRE", "sector": "Distribution", "country": "C\u00f4te d'Ivoire", "price": 2700, "per": 9.9, "yield": 6.1},
    "BBGC": {"name": "BRIDGE BANK GROUP COTE D'IVOIRE", "sector": "Finances", "country": "C\u00f4te d'Ivoire", "price": 7950, "per": 8.4, "yield": 6.8},
    "BICB": {"name": "BICI BENIN", "sector": "Finances", "country": "B\u00e9nin", "price": 7150, "per": 8.5, "yield": 6.4},
    "BICC": {"name": "BICI COTE D'IVOIRE", "sector": "Finances", "country": "C\u00f4te d'Ivoire", "price": 28150, "per": 10.8, "yield": 5.2},
    "BNBC": {"name": "BERNABE COTE D'IVOIRE", "sector": "Distribution", "country": "C\u00f4te d'Ivoire", "price": 1875, "per": 9.1, "yield": 7.0},
    "BOAB": {"name": "BANK OF AFRICA BENIN", "sector": "Finances", "country": "B\u00e9nin", "price": 8000, "per": 7.8, "yield": 8.0},
    "BOABF": {"name": "BANK OF AFRICA BURKINA FASO", "sector": "Finances", "country": "Burkina Faso", "price": 7390, "per": 7.9, "yield": 7.9},
    "BOAC": {"name": "BANK OF AFRICA COTE D'IVOIRE", "sector": "Finances", "country": "C\u00f4te d'Ivoire", "price": 10850, "per": 8.1, "yield": 7.6},
    "BOAM": {"name": "BANK OF AFRICA MALI", "sector": "Finances", "country": "Mali", "price": 5400, "per": 7.4, "yield": 7.2},
    "BOAN": {"name": "BANK OF AFRICA NIGER", "sector": "Finances", "country": "Niger", "price": 4690, "per": 7.5, "yield": 8.2},
    "BOAS": {"name": "BANK OF AFRICA SENEGAL", "sector": "Finances", "country": "S\u00e9n\u00e9gal", "price": 7650, "per": 8.0, "yield": 7.4},
    "CABC": {"name": "SICABLE COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 2400, "per": 8.5, "yield": 7.2},
    "CBIBF": {"name": "CORIS BANK INTERNATIONAL BF", "sector": "Finances", "country": "Burkina Faso", "price": 27495, "per": 7.1, "yield": 8.5},
    "CFAC": {"name": "CFAO MOTORS COTE D'IVOIRE", "sector": "Distribution", "country": "C\u00f4te d'Ivoire", "price": 1230, "per": 10.7, "yield": 5.4},
    "CIEC": {"name": "CIE COTE D'IVOIRE", "sector": "Services Publics", "country": "C\u00f4te d'Ivoire", "price": 4175, "per": 10.1, "yield": 7.1},
    "ECOC": {"name": "ECOBANK COTE D'IVOIRE", "sector": "Finances", "country": "C\u00f4te d'Ivoire", "price": 14490, "per": 7.7, "yield": 8.1},
    "ETIT": {"name": "ECOBANK TRANSNATIONAL INCORP.", "sector": "Finances", "country": "Togo", "price": 48, "per": 5.1, "yield": 5.5},
    "FTSC": {"name": "FILTISAC COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 1450, "per": 8.8, "yield": 7.0},
    "LNBB": {"name": "LOTERIE NATIONALE DU BENIN", "sector": "Autres", "country": "B\u00e9nin", "price": 3700, "per": 8.3, "yield": 7.8},
    "NEIC": {"name": "NEI-CEDA COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 1605, "per": 8.0, "yield": 6.5},
    "NSBC": {"name": "NSIA BANQUE COTE D'IVOIRE", "sector": "Finances", "country": "C\u00f4te d'Ivoire", "price": 15515, "per": 7.3, "yield": 7.8},
    "NTLC": {"name": "NESTLE COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 11485, "per": 11.5, "yield": 6.0},
    "ONTBF": {"name": "ONATEL BURKINA FASO", "sector": "Services Publics", "country": "Burkina Faso", "price": 2790, "per": 8.9, "yield": 8.1},
    "ORAC": {"name": "ORANGE COTE D'IVOIRE", "sector": "Services Publics", "country": "C\u00f4te d'Ivoire", "price": 19705, "per": 11.8, "yield": 5.8},
    "ORGT": {"name": "ORAGROUP TOGO", "sector": "Finances", "country": "Togo", "price": 2600, "per": 7.4, "yield": 4.2},
    "PALC": {"name": "PALM COTE D'IVOIRE", "sector": "Agriculture", "country": "C\u00f4te d'Ivoire", "price": 7550, "per": 6.5, "yield": 9.4},
    "PRSC": {"name": "TRACTAFRIC MOTORS COTE D'IVOIRE", "sector": "Distribution", "country": "C\u00f4te d'Ivoire", "price": 3410, "per": 9.4, "yield": 6.7},
    "SAFC": {"name": "SAFCA COTE D'IVOIRE", "sector": "Finances", "country": "C\u00f4te d'Ivoire", "price": 2550, "per": 9.6, "yield": 4.0},
    "SCRC": {"name": "SUCRIVOIRE COTE D'IVOIRE", "sector": "Agriculture", "country": "C\u00f4te d'Ivoire", "price": 1125, "per": 7.2, "yield": 8.0},
    "SDCC": {"name": "SODE COTE D'IVOIRE", "sector": "Services Publics", "country": "C\u00f4te d'Ivoire", "price": 10995, "per": 10.4, "yield": 6.9},
    "SDSC": {"name": "AFRICA GLOBAL LOGISTICS CI", "sector": "Transport", "country": "C\u00f4te d'Ivoire", "price": 2560, "per": 9.0, "yield": 7.3},
    "SEMC": {"name": "CROWN SIEM COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 1495, "per": 8.9, "yield": 5.9},
    "SGBC": {"name": "SOCIETE GENERALE COTE D'IVOIRE", "sector": "Finances", "country": "C\u00f4te d'Ivoire", "price": 37105, "per": 8.2, "yield": 7.5},
    "SHEC": {"name": "VIVO ENERGY COTE D'IVOIRE", "sector": "Distribution", "country": "C\u00f4te d'Ivoire", "price": 1945, "per": 9.2, "yield": 6.5},
    "SIBC": {"name": "SOCIETE IVOIRIENNE DE BANQUE", "sector": "Finances", "country": "C\u00f4te d'Ivoire", "price": 7055, "per": 7.6, "yield": 8.3},
    "SICC": {"name": "SICOR COTE D'IVOIRE", "sector": "Agriculture", "country": "C\u00f4te d'Ivoire", "price": 8400, "per": 11.0, "yield": 4.5},
    "SIVC": {"name": "AIR LIQUIDE COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 1525, "per": 10.2, "yield": 5.1},
    "SLBC": {"name": "SOLIBRA COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 37500, "per": 12.1, "yield": 4.9},
    "SMBC": {"name": "SMB COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 17650, "per": 9.5, "yield": 6.2},
    "SNTS": {"name": "SONATEL SENEGAL", "sector": "Services Publics", "country": "S\u00e9n\u00e9gal", "price": 3990, "per": 9.8, "yield": 6.8},
    "SOGC": {"name": "SOGB COTE D'IVOIRE", "sector": "Agriculture", "country": "C\u00f4te d'Ivoire", "price": 7930, "per": 6.9, "yield": 8.8},
    "SPHC": {"name": "SAPH COTE D'IVOIRE", "sector": "Agriculture", "country": "C\u00f4te d'Ivoire", "price": 7555, "per": 6.4, "yield": 9.1},
    "STAC": {"name": "SETAO COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 2290, "per": 9.3, "yield": 5.6},
    "STBC": {"name": "SITAB COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 20450, "per": 8.6, "yield": 7.7},
    "TTLC": {"name": "TOTALENERGIES MARKETING CI", "sector": "Distribution", "country": "C\u00f4te d'Ivoire", "price": 2815, "per": 11.2, "yield": 6.4},
    "TTLS": {"name": "TOTALENERGIES MARKETING SENEGAL", "sector": "Distribution", "country": "S\u00e9n\u00e9gal", "price": 3400, "per": 10.5, "yield": 6.9},
    "UNLC": {"name": "UNILEVER COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 44745, "per": 13.0, "yield": 4.5},
    "UNXC": {"name": "UNIWAX COTE D'IVOIRE", "sector": "Industrie", "country": "C\u00f4te d'Ivoire", "price": 1690, "per": 8.4, "yield": 6.8},
}


def clean_number(text):
    if not text:
        return 0.0
    cleaned = re.sub(r"[^0-9,.-]", "", text.replace("\xa0", "").replace(" ", ""))
    cleaned = cleaned.replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def compute_rsi(prices, period=14):
    if len(prices) < 2:
        return 50.0
    subset = prices[-(period + 1):]
    gains = []
    losses = []
    for i in range(1, len(subset)):
        diff = subset[i] - subset[i - 1]
        if diff >= 0:
            gains.append(diff)
            losses.append(0.0)
        else:
            gains.append(0.0)
            losses.append(abs(diff))
    avg_gain = sum(gains) / len(gains)
    avg_loss = sum(losses) / len(losses)
    if avg_loss == 0:
        return 100.0 if avg_gain > 0 else 50.0
    rs = avg_gain / avg_loss
    return round(100.0 - (100.0 / (1.0 + rs)), 1)


def load_existing_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return {s["code"]: s for s in data.get("stocks", []) if "code" in s}
    except Exception:
        return {}


def scrape_brvm():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"
    }
    scraped = {}

    for url in BRVM_URLS:
        try:
            resp = requests.get(url, headers=headers, timeout=25, verify=False)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            for table in soup.find_all("table"):
                for row in table.find_all("tr"):
                    cols = [c.get_text(strip=True) for c in row.find_all(["td", "th"])]
                    if len(cols) < 6:
                        continue
                    code = cols[0].strip().upper()
                    if not re.match(r"^[A-Z0-9]{3,6}$", code) or code in ("SYMBOLE", "CODE"):
                        continue

                    name = cols[1].strip()
                    volume = int(clean_number(cols[2]))
                    prev_price = clean_number(cols[3])
                    open_price = clean_number(cols[4])
                    close_price = clean_number(cols[5])
                    change = clean_number(cols[6]) if len(cols) > 6 else 0.0

                    price = close_price if close_price > 0 else (open_price if open_price > 0 else prev_price)
                    if price > 0:
                        scraped[code] = {
                            "name": name,
                            "price": price,
                            "change": round(change, 2),
                            "volume": volume
                        }
        except Exception as exc:
            print(f"Erreur lecture {url}: {exc}")

    return scraped


def main():
    existing = load_existing_data()
    live_map = scrape_brvm()

    all_codes = sorted(set(CATALOG_48.keys()) | set(existing.keys()) | set(live_map.keys()))
    final_stocks = []

    for code in all_codes:
        base = CATALOG_48.get(code, {"name": code, "sector": "Autre", "country": "UEMOA", "price": 1000, "per": 9.5, "yield": 6.0})
        old = existing.get(code, {})
        live = live_map.get(code, {})

        price = live.get("price") or old.get("price") or base["price"]
        change = live.get("change") if "change" in live else old.get("change", 0.0)
        volume = live.get("volume") if "volume" in live else old.get("volume", 0)
        name = live.get("name") or old.get("name") or base["name"]

        history = list(old.get("history", []))
        if not history:
            history = [price]
        elif history[-1] != price:
            history.append(price)
        history = history[-30:]

        rsi = compute_rsi(history) if len(history) >= 3 else old.get("rsi", 50.0)

        final_stocks.append({
            "code": code,
            "name": name,
            "sector": old.get("sector", base["sector"]),
            "country": old.get("country", base["country"]),
            "price": price,
            "change": change,
            "volume": volume,
            "rsi": rsi,
            "per": old.get("per", base["per"]),
            "yield": old.get("yield", base["yield"]),
            "history": history
        })

    now_utc = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
    status_label = f"{now_utc} ({len(live_map)}/{len(final_stocks)} en direct)" if live_map else f"Catalogue complet ({len(final_stocks)} titres)"

    payload = {
        "updated_at": status_label,
        "stocks": final_stocks
    }

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"Sauvegarde terminee : {len(final_stocks)} titres au total ({len(live_map)} mis a jour en direct).")


if __name__ == "__main__":
    main()
