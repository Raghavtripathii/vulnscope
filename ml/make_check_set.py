"""
Builds a small hand-written check set (64 snippets) that does not use the
template generator, so it shows how the models do on code they haven't memorised.

Run from the ml folder:  python make_check_set.py
Writes data/easy/check_set.csv with columns code,label,category,lang
"""
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parent / "data" / "easy" / "check_set.csv"
rows = []


def add(category, lang, label, code):
    rows.append({"code": code.strip("\n"), "label": label, "category": category, "lang": lang})


# ---------------------------------------------------------------- SQL injection, vulnerable
add("sql_injection", "python", 1, r"""
@app.route("/orders")
def orders():
    status = request.args.get("status")
    rows = db.execute(f"SELECT * FROM orders WHERE status = '{status}'").fetchall()
    return jsonify(rows)
""")
add("sql_injection", "python", 1, r"""
def find_product(cursor, name):
    sql = "SELECT id, price FROM products WHERE name = '%s'" % name
    cursor.execute(sql)
    return cursor.fetchall()
""")
add("sql_injection", "python", 1, r"""
def delete_comment(conn, comment_id):
    q = "DELETE FROM comments WHERE id = {}".format(comment_id)
    conn.execute(q)
    conn.commit()
""")
add("sql_injection", "python", 1, r"""
def list_users(cur, sort_column):
    cur.execute("SELECT name, email FROM users ORDER BY " + sort_column)
    return cur.fetchall()
""")
add("sql_injection", "python", 1, r"""
def search(request):
    term = request.GET["q"]
    return Article.objects.raw("SELECT * FROM blog_article WHERE title LIKE '%" + term + "%'")
""")
add("sql_injection", "javascript", 1, r"""
app.get("/user", (req, res) => {
  const sql = "SELECT * FROM users WHERE id = " + req.query.id;
  connection.query(sql, (err, rows) => res.json(rows));
});
""")
add("sql_injection", "javascript", 1, r"""
async function getAccount(pool, email) {
  const result = await pool.query(`SELECT * FROM accounts WHERE email = '${email}'`);
  return result.rows[0];
}
""")
add("sql_injection", "javascript", 1, r"""
function removeItem(sequelize, itemId) {
  return sequelize.query("DELETE FROM items WHERE id = " + itemId);
}
""")

# ---------------------------------------------------------------- SQL injection, safe
add("sql_injection", "python", 0, r"""
def get_user(conn, user_id):
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM users WHERE id = ?", (user_id,))
    return cur.fetchone()
""")
add("sql_injection", "python", 0, r"""
def find_orders(cursor, customer, status):
    cursor.execute(
        "SELECT * FROM orders WHERE customer = %s AND status = %s",
        (customer, status),
    )
    return cursor.fetchall()
""")
add("sql_injection", "python", 0, r"""
ALLOWED_COLUMNS = {"name", "email", "created_at"}

def list_users(cur, sort_column):
    if sort_column not in ALLOWED_COLUMNS:
        raise ValueError("bad sort column")
    cur.execute("SELECT name, email FROM users ORDER BY " + sort_column)
    return cur.fetchall()
""")
add("sql_injection", "python", 0, r"""
def active_sessions(session):
    return session.query(UserSession).filter(UserSession.expires_at > datetime.utcnow()).all()
""")
add("sql_injection", "python", 0, r"""
def count_users(cur):
    cur.execute("SELECT COUNT(*) FROM users")
    return cur.fetchone()[0]
""")
add("sql_injection", "javascript", 0, r"""
app.get("/user", (req, res) => {
  connection.query("SELECT * FROM users WHERE id = ?", [req.query.id], (err, rows) => res.json(rows));
});
""")
add("sql_injection", "javascript", 0, r"""
async function getAccount(pool, email) {
  const result = await pool.query("SELECT * FROM accounts WHERE email = $1", [email]);
  return result.rows[0];
}
""")
add("sql_injection", "javascript", 0, r"""
function removeItem(sequelize, itemId) {
  return sequelize.query("DELETE FROM items WHERE id = :id", { replacements: { id: itemId } });
}
""")

# ---------------------------------------------------------------- XSS, vulnerable
add("xss", "javascript", 1, r"""
function renderBio(user) {
  document.querySelector("#bio").innerHTML = user.bio;
}
""")
add("xss", "javascript", 1, r"""
const params = new URLSearchParams(window.location.search);
document.write("<h1>Welcome " + params.get("name") + "</h1>");
""")
add("xss", "javascript", 1, r"""
app.get("/hello", (req, res) => {
  res.send("<p>Hello " + req.query.name + "</p>");
});
""")
add("xss", "javascript", 1, r"""
$("#results").html("<li>" + searchTerm + "</li>");
""")
add("xss", "javascript", 1, r"""
function addMessage(list, msg) {
  list.insertAdjacentHTML("beforeend", `<li>${msg.text}</li>`);
}
""")
add("xss", "python", 1, r"""
@app.route("/greet")
def greet():
    name = request.args.get("name", "")
    return f"<h1>Hello {name}</h1>"
""")
add("xss", "python", 1, r"""
from markupsafe import Markup

def render_comment(comment):
    return Markup("<div class='comment'>" + comment.body + "</div>")
""")
add("xss", "python", 1, r"""
from django.utils.safestring import mark_safe

def show_title(request):
    return HttpResponse(mark_safe("<title>" + request.GET["t"] + "</title>"))
""")

# ---------------------------------------------------------------- XSS, safe
add("xss", "javascript", 0, r"""
function renderBio(user) {
  document.querySelector("#bio").textContent = user.bio;
}
""")
add("xss", "javascript", 0, r"""
app.get("/hello", (req, res) => {
  res.json({ greeting: "Hello " + req.query.name });
});
""")
add("xss", "javascript", 0, r"""
$("#results").text(searchTerm);
""")
add("xss", "javascript", 0, r"""
function addMessage(list, msg) {
  const item = document.createElement("li");
  item.textContent = msg.text;
  list.appendChild(item);
}
""")
add("xss", "javascript", 0, r"""
function setTitle(el) {
  el.innerHTML = "<strong>Loading...</strong>";
}
""")
add("xss", "python", 0, r"""
from markupsafe import escape

@app.route("/greet")
def greet():
    name = request.args.get("name", "")
    return "<h1>Hello " + str(escape(name)) + "</h1>"
""")
add("xss", "python", 0, r"""
@app.route("/greet")
def greet():
    return render_template("greet.html", name=request.args.get("name", ""))
""")
add("xss", "python", 0, r"""
def slugify(title):
    return title.lower().replace(" ", "-")
""")

# ---------------------------------------------------------------- Hardcoded secret, vulnerable
add("hardcoded_secret", "python", 1, r"""
API_SECRET = "9f2c7a41d8e34b6a9c01f5e7d2b84a63"

def fetch_data():
    return requests.get("https://api.example.com/data", params={"secret": API_SECRET})
""")
add("hardcoded_secret", "python", 1, r"""
def connect():
    return psycopg2.connect(host="db.internal", user="admin", password="Sup3rS3cret!2024")
""")
add("hardcoded_secret", "python", 1, r"""
SECRET_KEY = "django-insecure-8f3k29dk39dk2ks93kd92"
DEBUG = True
""")
add("hardcoded_secret", "python", 1, r"""
headers = {"Authorization": "Bearer 4d9c1e7a0b2f48e3a6d5c8f1b7e20934"}
response = requests.get("https://api.example.com/me", headers=headers)
""")
add("hardcoded_secret", "python", 1, r"""
SMTP_PASSWORD = "mailpass2023"

def send_report(body):
    server.login("reports@example.com", SMTP_PASSWORD)
    server.sendmail("reports@example.com", "team@example.com", body)
""")
add("hardcoded_secret", "javascript", 1, r"""
const client = new PaymentClient("live_key_7b3e9d2f41a84c6d8e05f1a2c9b73d48");
""")
add("hardcoded_secret", "javascript", 1, r"""
const config = {
  dbUser: "root",
  dbPassword: "toor12345",
  host: "localhost",
};
""")
add("hardcoded_secret", "javascript", 1, r"""
const WEBHOOK_SIGNING_KEY = "c41b9e7d2a6f4803b5e1d9a7f2c60e85";

function verify(req) {
  return sign(req.body, WEBHOOK_SIGNING_KEY) === req.headers["x-signature"];
}
""")

# ---------------------------------------------------------------- Hardcoded secret, safe
add("hardcoded_secret", "python", 0, r"""
import os

API_SECRET = os.environ["API_SECRET"]
""")
add("hardcoded_secret", "python", 0, r"""
def connect():
    return psycopg2.connect(host=os.getenv("DB_HOST"), user=os.getenv("DB_USER"), password=os.getenv("DB_PASSWORD"))
""")
add("hardcoded_secret", "python", 0, r"""
from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
""")
add("hardcoded_secret", "python", 0, r"""
def get_headers(token):
    return {"Authorization": "Bearer " + token}
""")
add("hardcoded_secret", "python", 0, r"""
password_min_length = 12
DEFAULT_TIMEOUT = 30
""")
add("hardcoded_secret", "javascript", 0, r"""
const client = new PaymentClient(process.env.PAYMENT_KEY);
""")
add("hardcoded_secret", "javascript", 0, r"""
const config = {
  dbUser: process.env.DB_USER,
  dbPassword: process.env.DB_PASSWORD,
  host: "localhost",
};
""")
add("hardcoded_secret", "javascript", 0, r"""
function validatePassword(password) {
  return password.length >= 12 && /[0-9]/.test(password);
}
""")

# ---------------------------------------------------------------- Broken authentication, vulnerable
add("broken_authentication", "python", 1, r"""
def check_login(db, username, password):
    row = db.execute("SELECT password FROM users WHERE username = ?", (username,)).fetchone()
    return row is not None and row[0] == password
""")
add("broken_authentication", "python", 1, r"""
import hashlib

def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()
""")
add("broken_authentication", "python", 1, r"""
import random

def make_reset_token():
    return str(random.randint(100000, 999999))
""")
add("broken_authentication", "python", 1, r"""
def current_user(token):
    data = jwt.decode(token, options={"verify_signature": False})
    return data["user_id"]
""")
add("broken_authentication", "python", 1, r"""
def login(username, password):
    if username == "admin" and password == "admin":
        session["is_admin"] = True
        return True
    return False
""")
add("broken_authentication", "javascript", 1, r"""
function createSessionId() {
  return Math.random().toString(36).slice(2);
}
""")
add("broken_authentication", "javascript", 1, r"""
app.post("/login", async (req, res) => {
  const user = await User.findOne({ name: req.body.name });
  if (user && user.password === req.body.password) {
    return res.send("ok");
  }
  res.status(401).send("no");
});
""")
add("broken_authentication", "javascript", 1, r"""
const jwt = require("jsonwebtoken");

function readToken(token) {
  return jwt.decode(token);
}
""")

# ---------------------------------------------------------------- Broken authentication, safe
add("broken_authentication", "python", 0, r"""
import bcrypt

def check_login(db, username, password):
    row = db.execute("SELECT pw_hash FROM users WHERE username = ?", (username,)).fetchone()
    return row is not None and bcrypt.checkpw(password.encode(), row[0])
""")
add("broken_authentication", "python", 0, r"""
import hashlib
import os

def hash_password(password):
    salt = os.urandom(16)
    return salt + hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200000)
""")
add("broken_authentication", "python", 0, r"""
import secrets

def make_reset_token():
    return secrets.token_urlsafe(32)
""")
add("broken_authentication", "python", 0, r"""
def current_user(token):
    data = jwt.decode(token, SIGNING_KEY, algorithms=["HS256"])
    return data["user_id"]
""")
add("broken_authentication", "python", 0, r"""
import hmac

def verify_signature(expected, given):
    return hmac.compare_digest(expected, given)
""")
add("broken_authentication", "javascript", 0, r"""
const crypto = require("crypto");

function createSessionId() {
  return crypto.randomBytes(32).toString("hex");
}
""")
add("broken_authentication", "javascript", 0, r"""
app.post("/login", async (req, res) => {
  const user = await User.findOne({ name: req.body.name });
  if (user && await bcrypt.compare(req.body.password, user.passwordHash)) {
    return res.send("ok");
  }
  res.status(401).send("no");
});
""")
add("broken_authentication", "javascript", 0, r"""
function readToken(token) {
  return jwt.verify(token, process.env.JWT_KEY, { algorithms: ["HS256"] });
}
""")

df = pd.DataFrame(rows)
OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"Wrote {len(df)} snippets to {OUT}")
print(df.groupby(["category", "label"]).size())