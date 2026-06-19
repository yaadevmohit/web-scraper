from bs4 import BeautifulSoup, Tag
def get_all_paragraphs(html: str):
    soup = BeautifulSoup(html, 'html.parser')
    main_tag = soup.find('main')
    p_tags = ""
    if main_tag and isinstance(main_tag, Tag):
        p_tags = main_tag.find_all('p')
    else:
        p_tags = soup.find_all('p')
    return p_tags

BOILERPLATE_PATTERNS = [
    # UI/auth noise
    "sign in", "sign up", "log in", "register", "password", "email",
    "subscribe", "subscription", "newsletter", "unsubscribe",
    "recaptcha", "error", "processing your request", "account",
    "privacy policy", "terms of use", "terms of service",
    "secure", "encrypted", "receipt", "purchase", "gift",
    "thank you", "logged in", "browser is out of date",
    "cancel anytime", "already subscribed", "promotional rates",
    # Comment section noise
    "join the conversation", "set a first and last name",
    "receive daily email", "reply to your comments",
]

BOILERPLATE_CLASSES = {
    "info-text", "help-block", "text-center", "secure-notice",
    "offer-rate", "offer-limits", "offer-cycle", "offer-savings",
    "offer-cancel", "rate-price", "rate-tax", "service-description",
    "purchase-success-checkmark", "lead", "user-help",
}



def is_boilerplate(tag) -> bool:
    # Check CSS class
    tag_classes = set(tag.get("class") or [])
    if tag_classes & BOILERPLATE_CLASSES:
        return True

    text = tag.get_text(separator=" ", strip=True).lower()

    # Skip very short blurbs

    # Check for boilerplate phrases
    return any(pattern in text for pattern in BOILERPLATE_PATTERNS)


def extract_article_text(html: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")

    # Prefer <main> or <article> tag, fall back to full page
    container = soup.find("main") or soup.find("article") or soup

    if isinstance(container, Tag):
        paragraphs = container.find_all("p")

        content_paragraphs = [
            p.get_text(separator=" ", strip=True)
            for p in paragraphs
            if not is_boilerplate(p)
        ]
        return "\n\n".join(content_paragraphs)
