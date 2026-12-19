import base64
import logging
import time

import requests

log = logging.getLogger("vinted_bot.ebay")

TOKEN_URL = "https://api.ebay.com/identity/v1/oauth2/token"
SEARCH_URL = "https://api.ebay.com/buy/browse/v1/item_summary/search"
SCOPE = "https://api.ebay.com/oauth/api_scope"
# eBay: Collectible Card Games > CCG Individual Cards
CCG_SINGLE_CARDS_CATEGORY = "183454"
PAGE_SIZE = 50


class EbayAuth:
    """Token aplikacji (client credentials) dla oficjalnego eBay Browse API - wspolny dla wszystkich wyszukiwan."""

    def __init__(self, client_id: str, client_secret: str):
        self._basic = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
        self._token = None
        self._expires_at = 0.0

    def token(self) -> str:
        if self._token and time.time() < self._expires_at - 60:
            return self._token
        resp = requests.post(
            TOKEN_URL,
            headers={"Authorization": f"Basic {self._basic}", "Content-Type": "application/x-www-form-urlencoded"},
            data={"grant_type": "client_credentials", "scope": SCOPE},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        self._token = data["access_token"]
        self._expires_at = time.time() + int(data.get("expires_in", 7200))
        return self._token


class EbayClient:
    """Ten sam interfejs co VintedClient: fetch_newest_listings() + fetch_description()."""

    def __init__(self, auth: EbayAuth, query: str, marketplace: str, delivery_country: str):
        self.auth = auth
        self.query = query
        self.marketplace = marketplace
        self.delivery_country = delivery_country
        # krotki opis z wynikow wyszukiwania - zeby fetch_description nie robil dodatkowych zapytan
        self._short_descriptions: dict[str, str] = {}

    @property
    def label(self) -> str:
        return f"eBay {self.marketplace}: {self.query}"

    def fetch_newest_listings(self, limit: int) -> list[dict]:
        # Tylko "Kup teraz": przy aukcjach aktualna cena to nie cena koncowa, wiec "rabat" bylby falszywy.
        filters = ["buyingOptions:{FIXED_PRICE}"]
        if self.delivery_country:
            filters.append(f"deliveryCountry:{self.delivery_country}")

        listings: list[dict] = []
        offset = 0
        while len(listings) < limit:
            resp = requests.get(
                SEARCH_URL,
                headers={
                    "Authorization": f"Bearer {self.auth.token()}",
                    "X-EBAY-C-MARKETPLACE-ID": self.marketplace,
                },
                params={
                    "q": self.query,
                    "category_ids": CCG_SINGLE_CARDS_CATEGORY,
                    "sort": "newlyListed",
                    "filter": ",".join(filters),
                    "limit": str(min(PAGE_SIZE, limit - len(listings))),
                    "offset": str(offset),
                },
                timeout=20,
            )
            resp.raise_for_status()
            items = resp.json().get("itemSummaries") or []
            if not items:
                break
            for item in items:
                listings.append(self._to_listing(item))
            offset += len(items)
        return listings[:limit]

    def _to_listing(self, item: dict) -> dict:
        url = item.get("itemWebUrl", "")
        self._short_descriptions[url] = item.get("shortDescription") or ""
        price = item.get("price") or {}
        return {
            # prefiks, zeby id z eBay nigdy nie zderzylo sie z id z Vinted we wspolnym state.json
            "id": f"ebay:{item['itemId']}",
            "title": item.get("title", ""),
            "price_amount": float(price.get("value") or 0),
            "price_currency": price.get("currency") or "USD",
            "url": url,
            "photo_url": (item.get("image") or {}).get("imageUrl"),
        }

    def fetch_description(self, item_url: str) -> str:
        return self._short_descriptions.get(item_url, "")
