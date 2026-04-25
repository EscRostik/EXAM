import sqlite3
import requests
import sqlite3
import requests
import tkinter as tk
class Database:
    def __init__(self, path="sites.db"):
        self.conn = sqlite3.connect(path)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT,
                title TEXT,
                content TEXT
            )
        """)
        self.conn.commit()
    def save_article(self, url, title, content):
        self.conn.execute(
            "INSERT INTO articles (url, title, content) VALUES (?, ?, ?)",
            (url, title, content)
        )
        self.conn.commit()
    def search(self, word):
        word = word.lower()
        cursor = self.conn.execute("SELECT url, title, content FROM articles")
        results = []
        for url, title, content in cursor.fetchall():
            count = content.lower().split().count(word)
            if count > 0:
                results.append((url, title, count))
        return sorted(results, key=lambda x: x[2], reverse=True)
    def close(self):
        self.conn.close()
class Parser:
    def __init__(self):
        self.headers = {
            "User-Agent": "MySearchApp/1.0 (student project)"
        }
    def search_wikipedia(self, word):
        params = {
            "action": "query",
            "list": "search",
            "srsearch": word,
            "format": "json",
            "srlimit": 10
        }
        try:
            response = requests.get(
                "https://uk.wikipedia.org/w/api.php",
                params=params,
                headers=self.headers,
                timeout=10
            )
            if not response.text:
                print("Порожня відповідь від Вікіпедії.")
                return []
            data = response.json()
            return data["query"]["search"]
        except Exception as e:
            print(f"Помилка пошуку: {e}")
            return []
    def get_content(self, title):
        params = {
            "action": "query",
            "titles": title,
            "prop": "extracts",
            "explaintext": True,
            "format": "json"
        }
        try:
            response = requests.get(
                "https://uk.wikipedia.org/w/api.php",
                params=params,
                headers=self.headers,
                timeout=10
            )
            if not response.text:
                return ""
            data = response.json()
            pages = data["query"]["pages"]
            page = next(iter(pages.values()))
            return page.get("extract", "")
        except Exception as e:
            print(f"Помилка завантаження статті: {e}")
            return ""
class Interface:
    def __init__(self, db, parser):
        self.db = db
        self.parser = parser

        self.root = tk.Tk()
        self.root.title("Пошук")

        tk.Label(self.root, text="Введіть слово:").pack(padx=10, pady=(10, 0))

        self.entry = tk.Entry(self.root, width=40)
        self.entry.pack(padx=10, pady=5)

        tk.Button(self.root, text="Шукати", command=self.search).pack(pady=5)
    def search(self):
        word = self.entry.get().strip()
        if not word:
            return
        print(f"Шукаю '{word}' у Вікіпедія")
        articles = self.parser.search_wikipedia(word)
        if not articles:
            print("Статей не знайдено.")
            return
        for article in articles:
            title = article["title"]
            content = self.parser.get_content(title)
            url = f"https://uk.wikipedia.org/wiki/{title.replace(' ', '_')}"
            self.db.save_article(url, title, content)
        results = self.db.search(word)
        if not results:
            print("Нічого не знайдено.")
        else:
            for i, (url, title, count) in enumerate(results, 1):
                print(f"{i}. {title} ({count} збігів) — {url}")
    def run(self):
        self.root.mainloop()
        self.db.close()
if __name__ == "__main__":
    db = Database()
    parser = Parser()
    ui = Interface(db, parser)
    ui.run()