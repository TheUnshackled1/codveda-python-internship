# Level 2 (Intermediate)

This folder contains the Level 2 Python Development Internship tasks.

## Setup & Dependencies

Install the required packages for Level 2 Tasks 2 & 3:
```bash
pip install -r Level_2_Intermediate/requirements.txt
```

## How to Run

### Task 1: To-Do List Application (GUI & CLI)
Launches the Tkinter To-Do List Manager with persistent JSON storage (`tasks.json` is auto-created when you add your first task):
```bash
python Level_2_Intermediate/task1_todo_list.py
```

Or run the command-line mode directly:
```bash
python Level_2_Intermediate/task1_todo_list.py --cli
```

#### 🖥️ Desktop Application Output Preview

| 01. Empty State (`tasks.json` ready) | 02. Tasks Added & Saved | 03. Task Marked Done | 04. Selection Error Handling |
| :---: | :---: | :---: | :---: |
| ![Empty State](screenshots/01_todo_empty.png) | ![Tasks Added](screenshots/02_todo_added.png) | ![Task Completed](screenshots/03_todo_completed.png) | ![Error Handling](screenshots/04_todo_error.png) |

---

### Task 2: Data Scraper (GUI & CLI)
Scrapes book titles, prices, ratings, and availability from `https://books.toscrape.com/` using `requests` + `BeautifulSoup` and exports to `scraped_books.csv`:
```bash
python Level_2_Intermediate/task2_data_scraper.py
```

Or run the command-line mode directly:
```bash
python Level_2_Intermediate/task2_data_scraper.py --cli
```

#### 🖥️ Desktop Application Output Preview

| 01. Ready State | 02. Scraped Books & CSV Saved | 03. Custom Page (`page-2.html`) | 04. HTTP 404 Error Handling |
| :---: | :---: | :---: | :---: |
| ![Ready State](screenshots/05_scraper_ready.png) | ![Scraped Books](screenshots/06_scraper_results.png) | ![Page 2](screenshots/07_scraper_page2.png) | ![HTTP Error](screenshots/08_scraper_error.png) |

---

### Task 3: API Integration (GUI & CLI)
Fetches live weather data for any city using the Open-Meteo REST API (`requests.get`) and displays formatted temperature, feels-like, humidity, wind speed, and conditions:
```bash
python Level_2_Intermediate/task3_api_integration.py
```

Or run the command-line mode directly:
```bash
python Level_2_Intermediate/task3_api_integration.py --cli --city Manila
```

#### 🖥️ Desktop Application Output Preview

| 01. Ready State | 02. Live Weather (`Manila`) | 03. Live Weather (`Tokyo`) | 04. City Not Found Handling |
| :---: | :---: | :---: | :---: |
| ![Ready State](screenshots/09_api_ready.png) | ![Manila Weather](screenshots/10_api_manila.png) | ![Tokyo Weather](screenshots/11_api_tokyo.png) | ![API Error](screenshots/12_api_error.png) |
