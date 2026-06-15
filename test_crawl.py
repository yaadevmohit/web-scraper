import unittest
from crawl import normalize_url, get_heading_from_html, get_first_paragraph_from_html, get_urls_from_html, get_images_from_html
from crawl import extract_page_data

class TestCrawl(unittest.TestCase):
    def test_normalize_url_protocol(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)
    def test_normalize_url_captials(self):
        input_url = "https://www.YObrother.com/asd"
        actual = normalize_url(input_url)
        expected = "www.yobrother.com/asd"
        self.assertEqual(actual, expected)
    def test_normalize_url_slash(self):
        input_url = "https://www.myhomie.com/asd/"
        actual = normalize_url(input_url)
        expected = "www.myhomie.com/asd"
        self.assertEqual(actual, expected)
    def test_normalize_url_http(self):
        input_url = "http://thereisDUDE.com/asd/"
        actual = normalize_url(input_url)
        expected = "thereisdude.com/asd"
        self.assertEqual(actual, expected)
    def test_get_heading_from_html_h1(self):
        input_html = "<h1>Learners log</h1><h2>You can log your learning here</h2>"
        actual = get_heading_from_html(input_html)
        expected = "Learners log"
        self.assertEqual(actual, expected)
    def test_get_heading_from_html_h2(self):
        input_html = "<h2>You can log your learning here</h2><p>yo bro pls log your learning here</p>"
        actual = get_heading_from_html(input_html)
        expected = "You can log your learning here"
        self.assertEqual(actual, expected)
    def test_get_heading_from_html_not_present(self):
        input_html = "<p>yo bro pls log your learning here</p>"
        actual = get_heading_from_html(input_html)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_priority(self):
        input_html = '''<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
            </body></html>
            '''
        actual = get_first_paragraph_from_html(input_html)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)
    
    def test_get_first_paragraph_from_html_outside_priority(self):
        input_html = '''<html><body>
            <p>Outside paragraph.</p>
            
            <div>
                <p>Main paragraph.</p>
            </div>
            <footer>
                <p>Outside paragraph in the footer</p>
            </footer>
            </body></html>
            '''
        actual = get_first_paragraph_from_html(input_html)
        expected = "Outside paragraph."
        self.assertEqual(actual, expected)
    def test_get_first_paragraph_from_html_not_present(self):
        input_html = '''<html><body>
            <div>
            </div>
            </body></html>
            '''
        expected = get_first_paragraph_from_html(input_html)
        self.assertEqual(expected, "")

    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)
    
    def test_get_urls_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/about"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/about"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_not_present(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)
    
    def test_get_images_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="https://crawler-test.com/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)
    
    def test_get_images_from_html_without_attr(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="https://crawler-test.com/logo.png" alt="Logo"><img alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = '''<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>'''
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"]
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_heading(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><p>This is the first paragraph.</p></body></html>'
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": [],
            "image_urls": []
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_first_paragraph_and_missing_attr(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img alt="Image 1"/></body></html>'
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": []
        }
        self.assertEqual(actual, expected)
    def test_extract_page_data_complex_html(self):
        input_url = "https://crawler-test.com"
        input_body = '''<html><body>
            <h1>Complex Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <a href="https://facebook.com">Link 2</a>
            <img src="/image1.jpg" alt="Image 1">
            <img src="/image2.jpg" alt="Image 2">
        </body></html>'''
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Complex Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1", "https://facebook.com"],
            "image_urls": ["https://crawler-test.com/image1.jpg", "https://crawler-test.com/image2.jpg"]
        }
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
