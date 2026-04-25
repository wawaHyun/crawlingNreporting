import json
from collections import Counter
import re
from datetime import datetime

CATEGORIES = {
    "동물/펫": ["강아지", "고양이", "햄스터", "펫", "동물", "멍", "냥", "고양", "새", "물고기"],
    "음식/먹방": ["먹", "식당", "밥", "음식", "요리", "맛집", "카페", "라면", "치킨", "커피", "술", "레시피"],
    "직장/일상": ["직장", "회사", "퇴근", "출근", "알바", "월급", "상사", "야근", "취업", "면접", "사무"],
    "연애/관계": ["연애", "남친", "여친", "결혼", "썸", "소개팅", "부부", "이별", "짝사랑", "데이트"],
    "시사/뉴스": ["정치", "뉴스", "미국", "중국", "일본", "정부", "대통령", "군", "전쟁", "경제", "사건"],
    "게임/IT": ["게임", "유튜브", "틱톡", "인스타", "앱", "AI", "컴퓨터", "스팀", "롤", "배그", "마인크래프트", "오버워치", "와우"],
    "운동/건강": ["운동", "헬스", "다이어트", "건강", "병원", "몸무게", "살", "PT", "필라테스"],
    "유머/드립": ["레전드", "미침", "대박", "웃긴", "ㅋㅋ", "억울", "황당", "어이없"],
    "영화/드라마": ["영화", "드라마", "넷플", "OTT", "시즌", "배우", "감독", "애니", "웹툰"],
    "자동차": ["자동차", "차", "운전", "주차", "BMW", "벤츠", "현대", "기아", "테슬라"],
    "스포츠": ["축구", "야구", "농구", "e스포츠", "올림픽", "선수", "경기", "승리", "패배"],
}

# 연재물 키워드 (숏츠 비추천)
SERIES_KEYWORDS = ["연재", "화", "편", "회차", "시즌", "만화"]

def clean_title(title):
    return re.sub(r'\s+\d+$', '', title).strip()

def categorize(title):
    for category, keywords in CATEGORIES.items():
        for kw in keywords:
            if kw in title:
                return category
    return "기타"

def is_series(title):
    return any(kw in title for kw in SERIES_KEYWORDS)

def extract_keywords(titles):
    words = []
    for title in titles:
        words += re.findall(r'[가-힣a-zA-Z]{2,}', title)
    stopwords = {
        "있는", "없는", "하는", "이번", "지금", "정말", "너무", "그냥", "진짜",
        "아직", "레전드", "있다", "없다", "한다", "된다", "같은", "이거", "저거",
        "기타", "잡담", "후기", "근황", "연재"
    }
    return [w for w in words if w not in stopwords]

def generate_report(posts):
    # 전역 중복 제거
    seen = set()
    unique_posts = []
    for p in posts:
        if p["link"] not in seen:
            seen.add(p["link"])
            unique_posts.append(p)
    posts = unique_posts

    titles = [clean_title(p["title"]) for p in posts]

    # 카테고리 분류
    category_counts = Counter(categorize(t) for t in titles)

    # 키워드 빈도
    keywords = extract_keywords(titles)
    top_keywords = Counter(keywords).most_common(15)

    # 카테고리별 대표 게시글 (중복 제거)
    category_posts = {}
    seen_titles = set()
    for post in posts:
        title = clean_title(post["title"])
        cat = categorize(title)
        if cat not in category_posts:
            category_posts[cat] = []
        if len(category_posts[cat]) < 3 and title not in seen_titles:
            seen_titles.add(title)
            category_posts[cat].append(title)

    # 숏츠 추천 (연재물 제외 + 중복 제거 + 점수 기반)
    # 연재물/카테고리성 제목 제외 키워드
    EXCLUDE_KEYWORDS = ["연재", "만화", "화", "역사", "자동차", "e스포츠", "창작", "버튜버"]
    
    # 숏츠에 잘 맞는 키워드 (공감, 반전, 일상, 이슈)
    SHORTS_BOOST = ["레전드", "억울", "대박", "실화", "미침", "황당", "공감", "후기",
                    "근황", "충격", "반전", "실제", "진짜", "ㄷㄷ", "헐"]

    shorts_candidates = []
    seen_shorts = set()

    for post in posts:
        title = clean_title(post["title"])

        # 연재물/카테고리 제목 제외
        if any(kw in title for kw in EXCLUDE_KEYWORDS):
            continue
        if title in seen_shorts:
            continue

        # 점수 계산
        keyword_score = sum(1 for kw, _ in top_keywords[:8] if kw in title)
        boost_score = sum(2 for kw in SHORTS_BOOST if kw in title)
        total_score = keyword_score + boost_score

        if total_score > 0:
            seen_shorts.add(title)
            shorts_candidates.append((total_score, title, post["link"]))

    shorts_candidates.sort(reverse=True)

    # 리포트 작성
    now = datetime.now().strftime("%Y년 %m월 %d일 %H:%M")
    report = []
    report.append("=" * 50)
    report.append(f"트렌드 리포트 — {now}")
    report.append("=" * 50)
    report.append(f"\n총 수집 게시글: {len(posts)}개 (중복 제거 후)\n")

    report.append("🔥 카테고리별 게시글 수")
    report.append("-" * 30)
    for cat, count in category_counts.most_common():
        bar = "█" * (count // 2)
        report.append(f"  {cat:<12} {count:>3}개  {bar}")

    report.append("\n💬 오늘의 핫 키워드 TOP 15")
    report.append("-" * 30)
    for i, (kw, cnt) in enumerate(top_keywords, 1):
        report.append(f"  {i:>2}. {kw} ({cnt}회)")

    report.append("\n📂 카테고리별 인기 게시글")
    report.append("-" * 30)
    for cat, cat_posts in category_posts.items():
        report.append(f"\n  [{cat}]")
        for title in cat_posts:
            report.append(f"    • {title}")

    report.append("\n" + "=" * 50)
    report.append("🎬 유튜브 숏츠 추천 TOP 10")
    report.append("=" * 50)
    for score, title, link in shorts_candidates[:10]:
        report.append(f"  ⭐ {title}")
        report.append(f"     {link}")

    result = "\n".join(report)

    with open("report.txt", "w", encoding="utf-8") as f:
        f.write(result)

    print(result)
    print("\n📄 report.txt 저장 완료!")

if __name__ == "__main__":
    with open("posts.json", "r", encoding="utf-8") as f:
        posts = json.load(f)
    generate_report(posts)