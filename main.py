import sys
import requests

def get_html(url: str):
    try:
        res = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
        if res.status_code >=400:
            raise ValueError("Doesn't exist or not able to found")
        if res.headers['content-type'] != "text/html":
            raise ValueError("Error: Data type is not html")
        return res.text
    except Exception as e:
        print(str(e))

def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    if len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
    print(get_html(sys.argv[1]))

if __name__ == "__main__":
    main()
