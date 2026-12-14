
import json
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.parse import urlparse


class ProductHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.metadata = {}
        self.json_ld = []
        self.inside_json_ld = False
        self.json_ld_content = ""
        self.inside_title = False
        self.title_content = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "meta":
            key = (
                attrs.get("property")
                or attrs.get("name")
                or attrs.get("itemprop")
            )
            value = attrs.get("content")

            if key and value:
                self.metadata[key.lower()] = value.strip()

        elif tag == "script":
            if "ld+json" in attrs.get("type", "").lower():
                self.inside_json_ld = True
                self.json_ld_content = ""

        elif tag == "title":
            self.inside_title = True

    def handle_data(self, data):
        if self.inside_json_ld:
            self.json_ld_content += data

        if self.inside_title:
            self.title_content += data

    def handle_endtag(self, tag):
        if tag == "script" and self.inside_json_ld:
            try:
                data = json.loads(self.json_ld_content.strip())
                self.json_ld.append(data)
            except (json.JSONDecodeError, TypeError):
                pass

            self.inside_json_ld = False
            self.json_ld_content = ""

        elif tag == "title":
            self.inside_title = False


def find_product(data):
    """Caută un obiect Product în datele JSON-LD."""

    if isinstance(data, list):
        for item in data:
            result = find_product(item)
            if result:
                return result

    elif isinstance(data, dict):
        item_type = data.get("@type", "")

        if isinstance(item_type, list):
            is_product = "Product" in item_type
        else:
            is_product = item_type == "Product"

        if is_product:
            return data

        # Unele site-uri folosesc @graph.
        if "@graph" in data:
            result = find_product(data["@graph"])
            if result:
                return result

        # Alte site-uri au datele în interiorul altor obiecte.
        for value in data.values():
            if isinstance(value, (dict, list)):
                result = find_product(value)
                if result:
                    return result

    return None


def get_image(product):
    image = product.get("image")

    if isinstance(image, list):
        image = image[0] if image else None

    if isinstance(image, dict):
        image = image.get("url") or image.get("contentUrl")

    return image if isinstance(image, str) else ""


def get_price(product):
    offers = product.get("offers", {})

    if isinstance(offers, list):
        offers = offers[0] if offers else {}

    if isinstance(offers, dict):
        price = offers.get("price")

        if price is None:
            price_spec = offers.get("priceSpecification", {})
            if isinstance(price_spec, dict):
                price = price_spec.get("price")

        currency = offers.get("priceCurrency", "")

        if price is not None:
            return f"{price} {currency}".strip()

    return ""


def extract_product(url):
    """
    Extrage numele, imaginea, descrierea și prețul
    din metadatele paginii sau din JSON-LD.
    """

    url = (url or "").strip()

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise ValueError("Introdu un link valid, care începe cu http:// sau https://.")

    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "ro-RO,ro;q=0.9,en;q=0.8"
        }
    )

    with urlopen(request, timeout=15) as response:
        html = response.read().decode(
            response.headers.get_content_charset() or "utf-8",
            errors="replace"
        )

    parser = ProductHTMLParser()
    parser.feed(html)

    metadata = parser.metadata

    name = (
        metadata.get("og:title")
        or metadata.get("twitter:title")
        or metadata.get("product:name")
        or parser.title_content.strip()
    )

    image = (
        metadata.get("og:image")
        or metadata.get("twitter:image")
        or metadata.get("og:image:url")
    )

    description = (
        metadata.get("og:description")
        or metadata.get("description")
        or metadata.get("twitter:description")
    )

    price = (
        metadata.get("product:price:amount")
        or metadata.get("og:price:amount")
    )

    # Încercăm și datele structurate JSON-LD.
    for json_data in parser.json_ld:
        product = find_product(json_data)

        if not product:
            continue

        name = name or product.get("name", "")
        image = image or get_image(product)
        description = description or product.get("description", "")
        price = price or get_price(product)

        break

    if not name and not image:
        raise ValueError(
            "Nu am putut identifica informațiile produsului. "
            "Magazinul poate bloca extragerea automată."
        )

    return {
        "name": name or "",
        "image": image or "",
        "description": description or "",
        "price": price or ""
    }
