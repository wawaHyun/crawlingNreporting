from crawling import crawl
from report import generate_report

if __name__ == "__main__":
    # 1. 크롤링
    results = crawl()  # scroll_count는 .env의 CRAWL_PAGES에서 읽어옴
    
    # 2. 리포트 생성
    print("\n리포트 생성 중...")
    generate_report(results)