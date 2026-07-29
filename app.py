from seo_generator import generate_seo
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, quote
import requests
import json
import re


class Handler(SimpleHTTPRequestHandler):

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path in ("/api/generate-seo", "/api/seo"):
            params = parse_qs(parsed.query)

            name = params.get("name", [""])[0].strip()
            keywords_raw = params.get("keywords", [""])[0].strip()

            if not name:
                return self.send_json({
                    "ok": False,
                    "error": "Не указано название товара"
                })

            keywords = [
                x.strip()
                for x in keywords_raw.split(",")
                if x.strip()
            ]

            try:
                result = generate_seo(name, keywords)
                return self.send_json(result)
            except Exception as e:
                return self.send_json({
                    "ok": False,
                    "error": "Ошибка генерации SEO: " + str(e)
                })

        if parsed.path == "/api/product":
            params = parse_qs(parsed.query)
            article = params.get("article", [""])[0].strip()

            if not article.isdigit():
                return self.send_json({
                    "ok": False,
                    "error": "Некорректный артикул"
                })

            try:
                # Получаем данные карточки Wildberries
                url = (
                    "https://card.wb.ru/cards/v4/detail"
                    "?appType=1"
                    "&curr=rub"
                    "&dest=-1257786"
                    "&spp=30"
                    "&nm=" + article
                )

                r = requests.get(
                    url,
                    timeout=15,
                    headers={
                        "User-Agent": "Mozilla/5.0",
                        "Accept": "application/json"
                    }
                )

                r.raise_for_status()
                data = r.json()

                products = data.get("products", [])

                if not products:
                    products = (
                        data.get("data", {})
                        .get("products", [])
                    )

                if not products:
                    return self.send_json({
                        "ok": False,
                        "error": "Товар не найден"
                    })

                p = products[0]

                name = p.get("name", "")
                brand = p.get("brand", "")
                rating = p.get("reviewRating", 0)
                feedbacks = p.get("feedbacks", 0)

                # Цена
                price = 0
                sizes = p.get("sizes", [])

                for size in sizes:
                    price_data = size.get("price", {})

                    if price_data.get("product"):
                        price = price_data["product"] / 100
                        break

                    if price_data.get("basic"):
                        price = price_data["basic"] / 100
                        break

                if not price:
                    raw_price = p.get("salePriceU", 0)
                    if raw_price:
                        price = raw_price / 100

                # -----------------------------
                # SEO-анализ названия
                # -----------------------------

                stop_words = {
                    "для", "и", "в", "на", "с", "со", "из",
                    "по", "к", "от", "до", "под", "над",
                    "при", "а", "или", "the"
                }

                words = re.findall(
                    r"[A-Za-zА-Яа-яЁё0-9]+",
                    name.lower()
                )

                words = [
                    word for word in words
                    if len(word) >= 3 and word not in stop_words
                ]

                # Убираем повторы
                unique_words = []
                for word in words:
                    if word not in unique_words:
                        unique_words.append(word)

                # Фразы из названия
                phrases = []

                for i in range(len(words) - 1):
                    phrase = words[i] + " " + words[i + 1]
                    if phrase not in phrases:
                        phrases.append(phrase)

                # Предполагаемые SEO-запросы.
                # Это НЕ статистика переходов покупателей.
                seo_queries = []

                for phrase in phrases[:10]:
                    seo_queries.append({
                        "query": phrase,
                        "type": "Фраза из названия"
                    })

                for word in unique_words[:15]:
                    seo_queries.append({
                        "query": word,
                        "type": "Ключевое слово"
                    })

                seo_score = 0

                if len(name) >= 20:
                    seo_score += 25

                if len(unique_words) >= 3:
                    seo_score += 25

                if len(unique_words) >= 5:
                    seo_score += 20

                if brand:
                    seo_score += 10

                if rating >= 4:
                    seo_score += 10

                if feedbacks > 0:
                    seo_score += 10

                seo_score = min(seo_score, 100)

                return self.send_json({
                    "ok": True,
                    "article": article,
                    "name": name,
                    "brand": brand,
                    "rating": rating,
                    "feedbacks": feedbacks,
                    "price": price,
                    "seo": {
                        "score": seo_score,
                        "keywords": unique_words,
                        "phrases": phrases,
                        "queries": seo_queries,
                        "note": (
                            "Ключевые слова сформированы из "
                            "названия карточки. Это SEO-анализ, "
                            "а не реальные данные о переходах "
                            "покупателей."
                        )
                    }
                })

            except requests.RequestException as e:
                return self.send_json({
                    "ok": False,
                    "error": "Ошибка Wildberries: " + str(e)
                })

            except Exception as e:
                return self.send_json({
                    "ok": False,
                    "error": str(e)
                })

        if parsed.path == "/":
            self.path = "/index_v2.html"
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path in ("/api/generate-seo", "/api/seo"):
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(length)
                data = json.loads(body.decode("utf-8"))

                name = str(data.get("name", "")).strip()
                keywords = data.get("keywords", [])

                if not name:
                    return self.send_json({
                        "ok": False,
                        "error": "Не указано название товара"
                    })

                if isinstance(keywords, str):
                    keywords = [
                        x.strip()
                        for x in keywords.replace("\n", ",").split(",")
                        if x.strip()
                    ]

                result = generate_seo(name, ", ".join(keywords))
                return self.send_json(result)

            except Exception as e:
                return self.send_json({
                    "ok": False,
                    "error": "Ошибка генерации SEO: " + str(e)
                })

        return self.send_json({
            "ok": False,
            "error": "Неизвестный POST endpoint"
        })

    def send_json(self, data):
        body = json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ).encode("utf-8")

        self.send_response(200)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.send_header(
            "Content-Length",
            str(len(body))
        )
        self.send_header(
            "Cache-Control",
            "no-store"
        )
        self.end_headers()
        self.wfile.write(body)


print("WB SEO Analyzer: http://127.0.0.1:8000")

HTTPServer(
    ("0.0.0.0", 8000),
    Handler
).serve_forever()
