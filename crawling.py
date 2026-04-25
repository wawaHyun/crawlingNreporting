from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import json
import re
from dotenv import load_dotenv
import os

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
SITE_DOMAIN = os.getenv("SITE_DOMAIN")
USER_AGENT = os.getenv("USER_AGENT")
CRAWL_PAGES = int(os.getenv("CRAWL_PAGES", 3))
CRAWL_DELAY = float(os.getenv("CRAWL_DELAY", 1.5))

if not BASE_URL:
    raise ValueError("BASE_URL is null")
if not SITE_DOMAIN:
    raise ValueError("SITE_DOMAIN is null")
if not USER_AGENT:
    raise ValueError("USER_AGENT is null")

def get_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"user-agent={USER_AGENT}")
    driver = webdriver.Chrome(options=options)
    return driver

def collect_posts(driver):
    links = driver.find_elements(By.CSS_SELECTOR, "a")
    posts = []
    for link in links:
        href = link.get_attribute("href") or ""
        title = link.text.strip()
        if re.search(rf"{re.escape(SITE_DOMAIN)}/\d+$", href) and title:
            posts.append({"title": title, "link": href})
    return posts

def crawl(scroll_count=CRAWL_PAGES):
    driver = get_driver()
    all_posts = []
    seen = set()

    # 독드립 주요 게시판 목록 (.env의 BASE_URL 기반)
    boards = [
        BASE_URL,
        BASE_URL + "dogdrip",
        BASE_URL + "userdog", 
        BASE_URL + "?mid=dogdrip&sort_index=popular",
        BASE_URL + "?mid=userdog&sort_index=popular",
    ]

    try:
        for board_url in boards:
            print(f"\n[게시판: {board_url}]")
            driver.get(board_url)
            time.sleep(3)

            for i in range(1, scroll_count + 1):
                posts = collect_posts(driver)
                new_posts = [p for p in posts if p["link"] not in seen]
                seen.update(p["link"] for p in new_posts)
                all_posts.extend(new_posts)
                print(f"  스크롤 {i}/{scroll_count} → 누적 {len(all_posts)}개")

                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(CRAWL_DELAY + 1)

    finally:
        driver.quit()

    with open("posts.json", "w", encoding="utf-8") as f:
        json.dump(all_posts, f, ensure_ascii=False, indent=2)
    print(f"\n총 {len(all_posts)}개 저장 → posts.json")
    return all_posts