import json
import re
from pathlib import Path
from bs4 import BeautifulSoup

DATA_DIR = Path(__file__).parent.parent / "data"


def parse_html(filepath):
    """解析教务系统保存的课表 HTML，提取课程数据"""
    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "lxml")

    courses = []
    seen = set()  # 去重用

    # 解析列表视图 (table2)，结构更规整
    for tbody in soup.select("#table2 tbody"):
        day_label = tbody.select_one(".week")
        if not day_label:
            continue
        day_text = day_label.text.strip()  # "星期一" ~ "星期日"
        day_map = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "日": 7}
        day_of_week = day_map.get(day_text[-1], 0)
        if day_of_week == 0:
            continue

        last_period_text = ""  # 处理 rowspan：上一行的节次信息
        for tr in tbody.select("tr"):
            festival = tr.select_one(".festival")
            if festival:
                period_text = festival.text.strip()
                last_period_text = period_text
            else:
                period_text = last_period_text  # 共用上一行的节次
            if not period_text:
                continue
            parts = period_text.split("-")
            start_period = int(parts[0])
            end_period = int(parts[1])

            con = tr.select_one(".timetable_con")
            if not con:
                continue

            title_el = con.select_one(".title")
            if not title_el:
                continue
            course_name = title_el.get_text(strip=True)

            # 提取各字段
            text = con.get_text("|", strip=True)
            # 格式: 课程名|周数：xxx|校区:xxx|上课地点：xxx|教师：xxx|教学班：xxx|...

            teacher = ""
            classroom = ""
            weeks = ""
            campus = ""

            teacher_m = re.search(r"教师\s*[：:]\s*(.+?)(?=\||校区|上课|教学班|考核|选课|课程学时|周学时|总学时|学分|$)", text)
            if teacher_m:
                teacher = teacher_m.group(1).strip()

            room_m = re.search(r"上课地点\s*[：:]\s*(.+?)(?=\||教师|教学班|考核|选课|课程学时|周学时|总学时|学分|$)", text)
            if room_m:
                classroom = room_m.group(1).strip()

            weeks_m = re.search(r"周数\s*[：:]\s*(.+?)(?=\||校区|上课|教师|教学班|考核|选课|课程学时|周学时|总学时|学分|$)", text)
            if weeks_m:
                weeks = weeks_m.group(1).strip()

            campus_m = re.search(r"校区\s*[：:]\s*(.+?)(?=\||上课|教师|教学班|考核|选课|课程学时|周学时|总学时|学分|$)", text)
            if campus_m:
                campus = campus_m.group(1).strip()

            # 去重
            key = f"{course_name}|{day_of_week}|{start_period}|{end_period}|{weeks}"
            if key in seen:
                continue
            seen.add(key)

            courses.append({
                "course_name": course_name,
                "teacher": teacher,
                "classroom": classroom,
                "campus": campus,
                "day_of_week": day_of_week,
                "start_period": start_period,
                "end_period": end_period,
                "weeks": weeks,
                "class_name": "AI通信2401",
            })

    return courses


def run(html_path=None):
    if html_path is None:
        html_path = r"C:\Users\lenovo\Desktop\个人课表查询.html"

    courses = parse_html(html_path)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    output_path = DATA_DIR / "courses.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(courses, f, ensure_ascii=False, indent=2)
    print(f"已从课表 HTML 解析出 {len(courses)} 条课程记录 -> {output_path}")
    return courses


if __name__ == "__main__":
    run()
