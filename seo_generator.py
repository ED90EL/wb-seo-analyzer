import re


def clean_keywords(text):
    parts = re.split(r'[,;\n]+', text)

    result = []
    seen = set()

    for part in parts:
        keyword = re.sub(r'\s+', ' ', part).strip()

        if not keyword:
            continue

        key = keyword.lower()

        if key not in seen:
            seen.add(key)
            result.append(keyword)

    return result


def generate_seo(name, keywords):
    keywords = clean_keywords(keywords)

    if not keywords:
        return {
            "ok": False,
            "error": "Введите ключевые слова"
        }

    product = (name or keywords[0]).strip()

    main = keywords[:15]
    extra = keywords[15:40]

    text = (
        f"{product} — практичный аксессуар для повседневного использования. "
        f"Товар подойдет тем, кто ищет {', '.join(main)}. "
    )

    if extra:
        text += (
            f"Также при выборе товара могут быть полезны запросы: "
            f"{', '.join(extra)}. "
        )

    text += (
        "Удобный вариант для повседневного использования, "
        "а также в качестве практичного подарка."
    )

    return {
        "ok": True,
        "description": text,
        "keywords": keywords,
        "used": keywords,
        "unused": [],
        "note": "",
        "length": len(text),
        "keywords_count": len(keywords),
        "coverage": 100 if keywords else 0,
        "seo_score": min(
            (20 if len(keywords) >= 5 else 0) +
            (20 if len(keywords) >= 15 else 0) +
            (15 if len(keywords) >= 25 else 0) +
            (15 if len(text) >= 300 else 0) +
            (15 if len(text) >= 500 else 0) +
            (15 if len(product) >= 10 else 0),
            100
        )
    }
