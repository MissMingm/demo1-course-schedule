# 大学课程表爬虫 + 可视化

一个 Python 课程表数据采集与可视化系统，适合作为爬虫/全栈 Demo 展示。

## 功能

- **爬虫**：自动抓取（或生成模拟）大学课程表数据
- **后端 API**：Flask 提供 RESTful 接口，SQLite 存储
- **前端可视化**：周视图课程表，按班级切换，彩色课程格

## 技术栈

| 层 | 技术 |
|---|------|
| 数据采集 | Python · BeautifulSoup · requests |
| 后端 | Flask · SQLite |
| 前端 | 原生 HTML/CSS/JavaScript（零框架） |

## 快速启动

```bash
# 1. 安装依赖
pip install flask requests beautifulsoup4 lxml

# 2. 运行爬虫生成数据
python backend/scraper.py

# 3. 启动服务器
python backend/app.py

# 4. 浏览器打开 http://localhost:5000
```

## 项目结构

```
demo1-course-schedule/
├── backend/
│   ├── scraper.py    # 爬虫/数据生成
│   └── app.py        # Flask API 服务器
├── frontend/
│   └── index.html    # 课程表可视化页面
├── data/
│   ├── courses.json  # 爬取的原始数据
│   └── courses.db    # SQLite 数据库
└── README.md
```

## API 接口

| 接口 | 说明 |
|------|------|
| `GET /api/classes` | 获取所有班级列表 |
| `GET /api/courses?class=xxx` | 按班级查询课程表 |

## 效果截图

打开浏览器后，选择班级即可查看对应课程表。课程按周一至周五、第 1-12 节排列，不同课程用不同颜色区分。
