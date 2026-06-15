from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup, Tag

def normalize_url(url: str) -> str:
    parsed_url = urlparse(url)
    full_path = f"{parsed_url.netloc}{parsed_url.path}"
    full_path = full_path.rstrip("/")
    return full_path.lower()

def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    h_tag = soup.find('h1') or soup.find('h2')
    return h_tag.get_text(strip=True) if isinstance(h_tag, Tag) else ""

def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    main_tag = soup.find('main')
    if isinstance(main_tag, Tag):
        p_tag = main_tag.find('p')
    else:
        p_tag = soup.find('p')
    return p_tag.get_text(strip=True) if isinstance(p_tag, Tag) else ""

def get_urls_from_html(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, 'html.parser')
    urls = []
    links = soup.find_all('a')
    for link in links:
        if not isinstance(link, Tag):
            continue
        href = link.get('href')
        if isinstance(href, str) and href:
            try:
                abs_url = urljoin(base_url, href)
                urls.append(abs_url)
            except Exception as e:
                print(f'{str(e)}: {href}')
    return urls

def get_images_from_html(html, base_url) -> list[str]:
    soup = BeautifulSoup(html, 'html.parser')
    urls = []
    imgs = soup.find_all('img')

    for img in imgs:
        if not isinstance(img, Tag):
            continue
        src = img.get('src')
        if isinstance(src, str) and src:
            try:
                abs_path = urljoin(base_url, src)
                urls.append(abs_path)
            except Exception as e:
                print(f'{str(e)}: {src}')
    return urls

from typing import TypedDict


class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]


def extract_page_data(html: str, page_url: str) -> PageData:
    return {
        'url': page_url,
        'heading': get_heading_from_html(html),
        'first_paragraph': get_first_paragraph_from_html(html),
        'outgoing_links': get_urls_from_html(html, page_url),
        'image_urls': get_images_from_html(html, page_url)
    }
