# VulnScope pilot: your 4 tasks

1. Open the VulnScope site and log in with your college email (register first if you haven't).
2. For each task below, paste the code into the scanner and press "Scan Code".
3. Read what the tool shows you, then fix the code yourself.
4. Paste your **fixed** code into the scanner and scan it once. Then paste the same fixed code into the answer form.
5. Go to the next task. You may not use any other tool or website for the answer.

There is one security problem in each task. Work alone. If you get stuck for more than 5 minutes, write "skipped" in the notes and go on.

---

## Task 1 (Python)

```python
import sqlite3

def get_orders(db_path, customer_name, status):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    query = "SELECT id, total FROM orders WHERE customer = '" + customer_name + "' AND status = '" + status + "'"
    cur.execute(query)
    return cur.fetchall()
```

## Task 2 (JavaScript)

```javascript
function showSearchResults(container, term, results) {
  let html = "<h3>Results for " + term + "</h3><ul>";
  for (const r of results) {
    html += "<li>" + r.title + "</li>";
  }
  html += "</ul>";
  container.innerHTML = html;
}
```

## Task 3 (Python)

```python
import requests

WEATHER_API_SECRET = "b7e41c9a2d5f4083a1c6e9d27f50b348"

def get_temperature(city):
    url = "https://api.weather.example.com/v1/current"
    response = requests.get(url, params={"city": city, "key": WEATHER_API_SECRET})
    return response.json()["temp"]
```

## Task 4 (Python)

```python
import hashlib

def register_user(db, username, password):
    password_hash = hashlib.md5(password.encode()).hexdigest()
    db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
    db.commit()

def login(db, username, password):
    row = db.execute("SELECT password_hash FROM users WHERE username = ?", (username,)).fetchone()
    return row is not None and row[0] == hashlib.md5(password.encode()).hexdigest()
```