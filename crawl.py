from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup, Tag
import requests
import asyncio
from types import TracebackType
import aiohttp 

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

# class 

class AsyncCrawler:
    def __init__(self, base_url: str, max_concurrency: int, max_pages: int) -> None:
        self.base_url = base_url
        self.base_domain = urlparse(self.base_url).netloc
        self.page_data: dict[str, PageData] = {}
        self.lock = asyncio.Lock()
        self.visited: set[str] = set()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.session: aiohttp.ClientSession | None = None
        self.max_pages = max_pages
        self.should_stop = False
        self.all_tasks: set[asyncio.Task[None]] = set()
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type: type[BaseException], exc_value: BaseException | None, exc_tb: TracebackType | None):
        assert self.session is not None
        await self.session.close()

    async def add_page_visit(self, normalized_url: str) -> bool:
        async with self.lock:
            if self.should_stop:
                return False
            if normalized_url in self.page_data:
                return False
            if len(self.visited) >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                return False
            self.visited.add(normalized_url)
            return True
    async def get_html(self, url: str) -> str | None:
        if self.session is None:
            return None
        try:
            async with self.session.get(url) as res:
                if res.status >=400:
                    print(f'Error: HTTP {res.status} for {url}')
                    return None
                content_type = res.headers.get("content-type", "")
                if "text/html" not in content_type:
                    print(f'Error: Skipping Non-Html {content_type} for {url}')
                    return None
                return await res.text()
        except Exception as e:
            print(f'Error fetching {url}: {e}')
            return None

    async def crawl_page(self, current_url: str) -> None:
        if self.should_stop:
            return 
        curr_url_obj = urlparse(current_url)
        if curr_url_obj.netloc != self.base_domain:
            return
        
        normalized_url = normalize_url(current_url)
        is_new = await self.add_page_visit(normalized_url)
        if not is_new:
            return
        
        async with self.semaphore:
            html = await self.get_html(current_url)
            if html is None:
                return
            page_info = extract_page_data(html, current_url)
            async with self.lock:
                self.page_data[normalized_url] = page_info
            next_urls = get_urls_from_html(html, self.base_url)
        if self.should_stop:
            return
        tasks: list[asyncio.Task[None]] = []
        for next_url in next_urls:
            task = asyncio.create_task(self.crawl_page(next_url))
            tasks.append(task)
            self.all_tasks.add(task)
            try:
                await asyncio.gather(*tasks, return_exceptions=True)
            finally:
                for task in tasks:
                    self.all_tasks.discard(task)
    async def crawl(self) -> dict[str, PageData]:
        await self.crawl_page(self.base_url)
        return self.page_data

async def crawl_site_async(base_url: str, max_concurrency: int, max_pages: int) -> dict[str, PageData]:
    async with AsyncCrawler(base_url, max_concurrency, max_pages) as crawler:
        return await crawler.crawl()