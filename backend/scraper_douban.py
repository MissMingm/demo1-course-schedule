import json
import re
import time
from pathlib import Path
import requests
from bs4 import BeautifulSoup

DATA_DIR = Path(__file__).parent.parent / "data"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def scrape_page(start):
    """抓取一页（25 部电影）"""
    url = f"https://movie.douban.com/top250?start={start}"
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    movies = []
    for item in soup.select(".item"):
        # 排名
        rank_el = item.select_one("em")
        rank = int(rank_el.text.strip()) if rank_el else 0

        # 标题
        title_el = item.select_one(".title")
        title = title_el.text.strip() if title_el else ""

        # 评分
        rating_el = item.select_one(".rating_num")
        rating = float(rating_el.text.strip()) if rating_el else 0.0

        # 评价人数
        rating_people_el = item.select_one(".star span:last-child")
        rating_people = rating_people_el.text.strip() if rating_people_el else ""

        # 短评
        quote_el = item.select_one(".inq")
        quote = quote_el.text.strip() if quote_el else ""

        # 导演/演员/年份/类型 — 在 <p class=""> 中
        info_el = item.select_one(".bd p")
        info_text = info_el.get_text(strip=True) if info_el else ""
        # 格式: "导演: 弗兰克·德拉邦特 主演: 蒂姆·罗宾斯 ... 1994 / 美国 / 犯罪 剧情"
        director = ""
        year = ""
        country = ""
        genre = ""

        if info_text:
            parts = info_text.split("\n")
            # 第一行: 导演 & 主演
            first_line = parts[0] if parts else ""
            dir_match = re.search(r"导演:\s*(.+?)(?:\s+主演:|$)", first_line)
            if dir_match:
                director = dir_match.group(1).strip()

            # 第二行: 年份 / 国家 / 类型
            second_line = parts[-1] if len(parts) > 1 else first_line
            meta = [m.strip() for m in second_line.split("/")]
            if len(meta) >= 1:
                year = meta[0]
            if len(meta) >= 2:
                country = meta[1]
            if len(meta) >= 3:
                genre = meta[2]

        movies.append({
            "rank": rank,
            "title": title,
            "rating": rating,
            "rating_people": rating_people,
            "quote": quote,
            "director": director,
            "year": year,
            "country": country,
            "genre": genre,
        })

    return movies


def run():
    all_movies = []
    for page in range(10):  # 0, 25, 50, ..., 225
        start = page * 25
        print(f"正在抓取第 {page + 1} 页 (start={start})...")
        try:
            movies = scrape_page(start)
            all_movies.extend(movies)
            print(f"  抓取到 {len(movies)} 部")
        except Exception as e:
            print(f"  第 {page + 1} 页失败: {e}")
        time.sleep(2)  # 礼貌爬取，避免被封

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    output_path = DATA_DIR / "douban.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_movies, f, ensure_ascii=False, indent=2)
    print(f"\n共抓取 {len(all_movies)} 部电影 -> {output_path}")
    return all_movies


if __name__ == "__main__":
    run()
