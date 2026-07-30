
let currentProduct = null;


function showMessage(text, error = false) {

    const box = document.getElementById("message");

    box.classList.remove("hidden");

    box.innerHTML = error
        ? '<div class="error">' + text + '</div>'
        : text;
}


function hideMessage() {

    document
        .getElementById("message")
        .classList.add("hidden");
}


async function analyzeProduct() {

    hideMessage();

    const article =
        document.getElementById("article")
        .value
        .trim();

    if (!article) {
        showMessage("Введите артикул товара.", true);
        return;
    }

    showMessage("Получаем данные Wildberries...");

    try {

        const response = await fetch(
            "/api/product?article=" +
            encodeURIComponent(article)
        );

        const data = await response.json();

        if (!data.ok) {
            showMessage(data.error || "Ошибка анализа.", true);
            return;
        }

        currentProduct = data;

        document.getElementById("pArticle").textContent =
            data.article || "-";

        document.getElementById("pName").textContent =
            data.name || "-";

        document.getElementById("pBrand").textContent =
            data.brand || "-";

        document.getElementById("pRating").textContent =
            data.rating ?? "-";

        document.getElementById("pFeedbacks").textContent =
            data.feedbacks ?? "-";

        document.getElementById("pPrice").textContent =
            data.price ?? "-";

        document
            .getElementById("productCard")
            .classList.remove("hidden");

        document
            .getElementById("seoBlock")
            .classList.remove("hidden");

        const seo = data.seo || {};
        const kws = Array.isArray(seo.keywords) ? seo.keywords : [];
        document.getElementById("score").textContent = (seo.score ?? 0) + "/100";
        document.getElementById("keywordsCount").textContent = kws.length;
        document.getElementById("coverage").textContent = kws.length ? "100" : "0";
        document.getElementById("descriptionLength").textContent = "0";
        document.getElementById("seoDescription").value = "";
        document.getElementById("usedKeywords").textContent = kws.length ? kws.join(", ") : "Ключевые слова не найдены";
        document.getElementById("unusedKeywords").textContent = "";
        document.getElementById("seoNote").textContent = seo.note || "";
        document.getElementById("seoResult").classList.remove("hidden");

        hideMessage();

    } catch (error) {

        showMessage(
            "Ошибка соединения: " + error.message,
            true
        );
    }
}


async function generateSEO() {

    hideMessage();


    const selectedKeywords = Array.from(
        document.querySelectorAll(".keywordCheck:checked")
    ).map(cb => cb.value);

    const keywords = selectedKeywords.length
        ? selectedKeywords.join(", ")
        : document.getElementById("keywords").value.trim();

    if (!keywords) {
        showMessage(
            "Введите ключевые слова.",
            true
        );
        return;
    }

    showMessage("Создаём SEO-описание...");

    try {

        const response = await fetch(
            "/api/generate-seo",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    name: currentProduct?.name || keywords.split(/[\n,]+/)[0].trim(),
                    keywords: keywords
                })
            }
        );

        const data = await response.json();

        if (!data.ok) {
            showMessage(
                data.error || "Ошибка генерации.",
                true
            );
            return;
        }

        document.getElementById("score").textContent =
            data.seo_score + "/100";

        const scoreElement =
            document.getElementById("score");

        scoreElement.className =
            "score " +
            (data.seo_score >= 80 ? "good" : "warning");


        document.getElementById("coverage").textContent =
            data.coverage;

        document.getElementById("keywordsCount").textContent =
            data.keywords_count;

        document.getElementById("descriptionLength").textContent =
            (data.length ?? 0);

        document.getElementById("seoDescription").value =
            data.description;


        document.getElementById("usedKeywords").textContent =
            (data.used || []).length
                ? data.used.join(", ")
                : "Нет";


        document.getElementById("unusedKeywords").textContent =
            (data.unused || []).length
                ? data.unused.join(", ")
                : "Нет";


        document.getElementById("seoNote").textContent =
            data.note || "";


        document
            .getElementById("seoResult")
            .classList.remove("hidden");

        hideMessage();

        document
            .getElementById("seoResult")
            .scrollIntoView({
                behavior: "smooth"
            });

    } catch (error) {

        showMessage(
            "Ошибка соединения: " + error.message,
            true
        );
    }
}


async function copySEO() {

    const text =
        document.getElementById("seoDescription").value;

    if (!text) {
        return;
    }

    try {

        await navigator.clipboard.writeText(text);

        showMessage(
            "SEO-описание скопировано."
        );

    } catch (error) {

        const area =
            document.getElementById("seoDescription");

        area.select();

        document.execCommand("copy");

        showMessage(
            "SEO-описание скопировано."
        );
    }
}

