import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _require(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Brak wymaganej zmiennej srodowiskowej: {name}. Uzupelnij plik .env")
    return value


_DEFAULT_SEARCH_URLS = (
    "https://www.vinted.pl/catalog?search_text=pokemon%20jungle&order=newest_first,"
    "https://www.vinted.pl/catalog?search_text=pokemon%201st%20ed&order=newest_first,"
    "https://www.vinted.pl/catalog?search_text=pokemon%20neo&order=newest_first,"
    "https://www.vinted.pl/catalog?search_text=pokemon%20fossil&order=newest_first,"
    "https://www.vinted.pl/catalog?search_text=pokemon%20skyridge&order=newest_first,"
    "https://www.vinted.pl/catalog?search_text=pokemon%20aquapolis&order=newest_first,"
    "https://www.vinted.pl/catalog?search_text=pokemon%20gold%20star&order=newest_first,"
    "https://www.vinted.pl/catalog?search_text=pokemon%20banned&order=newest_first"
)
# Lista linkow wyszukiwania Vinted rozdzielonych przecinkiem - bot sprawdza kazdy z osobna,
# ale ogloszenia sa deduplikowane globalnie (jedno id = sprawdzone raz, niezaleznie z ktorego wyszukiwania).
VINTED_SEARCH_URLS = [
    url.strip()
    for url in os.environ.get("VINTED_SEARCH_URLS", _DEFAULT_SEARCH_URLS).split(",")
    if url.strip()
]
# eBay - oficjalne Browse API (klucze z developer.ebay.com, keyset "Production").
# Bez kluczy bot po prostu pomija eBay.
EBAY_CLIENT_ID = os.environ.get("EBAY_CLIENT_ID", "").strip()
EBAY_CLIENT_SECRET = os.environ.get("EBAY_CLIENT_SECRET", "").strip()
# EBAY_US = ebay.com (najwiecej gradowanych kart), EBAY_DE = ebay.de (blizej, bez cla z UE), EBAY_GB itd.
EBAY_MARKETPLACE = os.environ.get("EBAY_MARKETPLACE", "EBAY_US").strip()
# tylko oferty z wysylka do tego kraju (pusty = bez filtra)
EBAY_DELIVERY_COUNTRY = os.environ.get("EBAY_DELIVERY_COUNTRY", "PL").strip()
_DEFAULT_EBAY_QUERIES = (
    "pokemon jungle,pokemon 1st edition,pokemon neo,pokemon fossil,"
    "pokemon skyridge,pokemon aquapolis,pokemon gold star,pokemon banned"
)
EBAY_SEARCH_QUERIES = [
    q.strip() for q in os.environ.get("EBAY_SEARCH_QUERIES", _DEFAULT_EBAY_QUERIES).split(",") if q.strip()
]
POKEMONPRICETRACKER_API_KEY = _require("POKEMONPRICETRACKER_API_KEY")
DISCORD_WEBHOOK_URL = _require("DISCORD_WEBHOOK_URL")
# Zakres rabatu wzgledem ceny referencyjnej: dodatnie wartosci = tansze, ujemne = drozsze.
# Domyslnie: od 2% drozej do 40% taniej (powyzej 40% taniej to zwykle bledne dopasowanie karty).
MIN_DISCOUNT_PERCENT = float(os.environ.get("MIN_DISCOUNT_PERCENT", "-2"))
MAX_DISCOUNT_PERCENT = float(os.environ.get("MAX_DISCOUNT_PERCENT", "40"))
MIN_SALES_SAMPLE = int(os.environ.get("MIN_SALES_SAMPLE", "1"))
MAX_LISTINGS_PER_RUN = int(os.environ.get("MAX_LISTINGS_PER_RUN", "200"))
# Ile ogloszen bez PSA w tytule sprawdzic dodatkowo przez pobranie opisu (dociazenie Vinted per przebieg).
MAX_DESCRIPTION_FETCHES_PER_RUN = int(os.environ.get("MAX_DESCRIPTION_FETCHES_PER_RUN", "50"))

STATE_FILE = BASE_DIR / "state.json"
LOG_FILE = BASE_DIR / "bot.log"
ACTIVITY_LOG_FILE = BASE_DIR / "activity_log.csv"
