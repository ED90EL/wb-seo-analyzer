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

    main = keywords[:4]
    extra = keywords[4:8]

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
        "length": len(text)
    }
