"""Build the "easy" Python/JavaScript vulnerability dataset from code templates.

Why this exists: the cleaned CVEfixes test set is hard (every model is near chance),
so we also want an easier setting, like the template-based benchmarks used in other
papers (SARD-style). The snippets are generated from templates, not taken from repos.

Run from the ml/ folder:
    python make_easy_dataset.py

Writes into ml/data/easy/:
    random_{train,val,test}.csv    random 80/10/10 split (templates are shared, so easy)
    heldout_{train,val,test}.csv   whole template variants held out (harder, more honest)
"""
import csv
import random
import string
from pathlib import Path

SEED = 7
PER_GROUP = 600  # samples per (class, language, label)
OUT_DIR = Path("data/easy")

# Placeholders look like <<name>> so they never clash with JS ${...} or Python {...}.
# Each list holds 4 variants. Variant 3 goes to test and 2 to validation in the
# held-out split, so the model has to cope with a pattern it never saw in training.
T = {}

# ---------- SQL injection ----------
T[("sql_injection", "python", 1)] = [
    'def <<fn>>(conn, <<var>>):\n    cur = conn.cursor()\n    cur.execute("SELECT * FROM <<table>> WHERE <<col>> = \'" + <<var>> + "\'")\n    return cur.fetchall()\n',
    'def <<fn>>(conn, <<var>>):\n    cur = conn.cursor()\n    cur.execute(f"SELECT * FROM <<table>> WHERE <<col>> = \'{<<var>>}\'")\n    return cur.fetchall()\n',
    'def <<fn>>(conn, <<var>>):\n    cur = conn.cursor()\n    query = "SELECT * FROM <<table>> WHERE <<col>> = \'%s\'" % <<var>>\n    cur.execute(query)\n    return cur.fetchall()\n',
    'def <<fn>>(db, <<var>>):\n    sql = "DELETE FROM <<table>> WHERE <<col>> = {}".format(<<var>>)\n    db.execute(sql)\n    db.commit()\n',
]
T[("sql_injection", "python", 0)] = [
    'def <<fn>>(conn, <<var>>):\n    cur = conn.cursor()\n    cur.execute("SELECT * FROM <<table>> WHERE <<col>> = ?", (<<var>>,))\n    return cur.fetchall()\n',
    'def <<fn>>(conn, <<var>>):\n    cur = conn.cursor()\n    cur.execute("SELECT * FROM <<table>> WHERE <<col>> = %s", (<<var>>,))\n    return cur.fetchall()\n',
    'def <<fn>>(conn, <<var>>):\n    cur = conn.cursor()\n    query = "SELECT * FROM <<table>> WHERE <<col>> = :value"\n    cur.execute(query, {"value": <<var>>})\n    return cur.fetchall()\n',
    'def <<fn>>(db, <<var>>):\n    sql = "DELETE FROM <<table>> WHERE <<col>> = ?"\n    db.execute(sql, (<<var>>,))\n    db.commit()\n',
]
T[("sql_injection", "javascript", 1)] = [
    'function <<fn>>(db, <<var>>) {\n  return db.query("SELECT * FROM <<table>> WHERE <<col>> = \'" + <<var>> + "\'");\n}\n',
    'function <<fn>>(db, <<var>>) {\n  return db.query(`SELECT * FROM <<table>> WHERE <<col>> = \'${<<var>>}\'`);\n}\n',
    'async function <<fn>>(pool, <<var>>) {\n  const sql = "SELECT * FROM <<table>> WHERE <<col>> = " + <<var>>;\n  const result = await pool.query(sql);\n  return result.rows;\n}\n',
    'function <<fn>>(connection, <<var>>, done) {\n  connection.query("DELETE FROM <<table>> WHERE <<col>> = \'" + <<var>> + "\'", done);\n}\n',
]
T[("sql_injection", "javascript", 0)] = [
    'function <<fn>>(db, <<var>>) {\n  return db.query("SELECT * FROM <<table>> WHERE <<col>> = ?", [<<var>>]);\n}\n',
    'function <<fn>>(db, <<var>>) {\n  return db.query("SELECT * FROM <<table>> WHERE <<col>> = $1", [<<var>>]);\n}\n',
    'async function <<fn>>(pool, <<var>>) {\n  const sql = "SELECT * FROM <<table>> WHERE <<col>> = $1";\n  const result = await pool.query(sql, [<<var>>]);\n  return result.rows;\n}\n',
    'function <<fn>>(connection, <<var>>, done) {\n  connection.query("DELETE FROM <<table>> WHERE <<col>> = ?", [<<var>>], done);\n}\n',
]

# ---------- XSS ----------
T[("xss", "python", 1)] = [
    'from flask import request\n\ndef <<fn>>():\n    <<var>> = request.args.get("<<var>>", "")\n    return "<h1>Hello " + <<var>> + "</h1>"\n',
    'from flask import request\n\ndef <<fn>>():\n    <<var>> = request.args.get("<<var>>", "")\n    return f"<div class=\'msg\'>{<<var>>}</div>"\n',
    'from flask import request, render_template_string\n\ndef <<fn>>():\n    <<var>> = request.form["<<var>>"]\n    return render_template_string("<p>" + <<var>> + "</p>")\n',
    'from flask import request, Markup\n\ndef <<fn>>():\n    <<var>> = request.args.get("<<var>>", "")\n    return Markup("<span>%s</span>" % <<var>>)\n',
]
T[("xss", "python", 0)] = [
    'from flask import request\nfrom markupsafe import escape\n\ndef <<fn>>():\n    <<var>> = request.args.get("<<var>>", "")\n    return "<h1>Hello " + str(escape(<<var>>)) + "</h1>"\n',
    'from flask import request\nfrom markupsafe import escape\n\ndef <<fn>>():\n    <<var>> = request.args.get("<<var>>", "")\n    return f"<div class=\'msg\'>{escape(<<var>>)}</div>"\n',
    'from flask import request, render_template_string\n\ndef <<fn>>():\n    <<var>> = request.form["<<var>>"]\n    return render_template_string("<p>{{ value }}</p>", value=<<var>>)\n',
    'from flask import request\nfrom markupsafe import Markup, escape\n\ndef <<fn>>():\n    <<var>> = request.args.get("<<var>>", "")\n    return Markup("<span>%s</span>") % escape(<<var>>)\n',
]
T[("xss", "javascript", 1)] = [
    'function <<fn>>(<<var>>) {\n  document.getElementById("<<table>>").innerHTML = <<var>>;\n}\n',
    'function <<fn>>() {\n  const <<var>> = new URLSearchParams(location.search).get("<<var>>");\n  document.getElementById("<<table>>").innerHTML = "<b>" + <<var>> + "</b>";\n}\n',
    'function <<fn>>(<<var>>) {\n  document.write("<p>" + <<var>> + "</p>");\n}\n',
    'function <<fn>>(<<var>>) {\n  const box = document.querySelector(".<<table>>");\n  box.insertAdjacentHTML("beforeend", `<li>${<<var>>}</li>`);\n}\n',
]
T[("xss", "javascript", 0)] = [
    'function <<fn>>(<<var>>) {\n  document.getElementById("<<table>>").textContent = <<var>>;\n}\n',
    'function <<fn>>() {\n  const <<var>> = new URLSearchParams(location.search).get("<<var>>");\n  document.getElementById("<<table>>").textContent = <<var>>;\n}\n',
    'function <<fn>>(<<var>>) {\n  const p = document.createElement("p");\n  p.textContent = <<var>>;\n  document.body.appendChild(p);\n}\n',
    'function <<fn>>(<<var>>) {\n  const box = document.querySelector(".<<table>>");\n  box.insertAdjacentHTML("beforeend", `<li>${DOMPurify.sanitize(<<var>>)}</li>`);\n}\n',
]

# ---------- Hardcoded secrets ----------
T[("hardcoded_secret", "python", 1)] = [
    'API_KEY = "<<secret>>"\n\ndef <<fn>>():\n    return requests.get("https://api.example.com/<<table>>", headers={"Authorization": API_KEY})\n',
    'def <<fn>>():\n    password = "<<secret>>"\n    return connect(host="localhost", user="admin", password=password)\n',
    'DB_PASSWORD = "<<secret>>"\n\ndef <<fn>>():\n    return psycopg2.connect(dbname="<<table>>", user="app", password=DB_PASSWORD)\n',
    'def <<fn>>():\n    client = Client(token="<<secret>>")\n    return client.<<table>>.list()\n',
]
T[("hardcoded_secret", "python", 0)] = [
    'import os\n\nAPI_KEY = os.environ["API_KEY"]\n\ndef <<fn>>():\n    return requests.get("https://api.example.com/<<table>>", headers={"Authorization": API_KEY})\n',
    'import os\n\ndef <<fn>>():\n    password = os.getenv("DB_PASSWORD")\n    return connect(host="localhost", user="admin", password=password)\n',
    'import os\n\nDB_PASSWORD = os.environ.get("DB_PASSWORD", "")\n\ndef <<fn>>():\n    return psycopg2.connect(dbname="<<table>>", user="app", password=DB_PASSWORD)\n',
    'import os\n\ndef <<fn>>():\n    client = Client(token=os.environ["SERVICE_TOKEN"])\n    return client.<<table>>.list()\n',
]
T[("hardcoded_secret", "javascript", 1)] = [
    'const apiKey = "<<secret>>";\n\nfunction <<fn>>() {\n  return fetch("https://api.example.com/<<table>>", { headers: { Authorization: apiKey } });\n}\n',
    'function <<fn>>() {\n  const password = "<<secret>>";\n  return mysql.createConnection({ host: "localhost", user: "admin", password });\n}\n',
    'const config = {\n  dbPassword: "<<secret>>",\n  host: "localhost",\n};\n\nfunction <<fn>>() {\n  return connect(config);\n}\n',
    'function <<fn>>() {\n  const client = new Client({ token: "<<secret>>" });\n  return client.<<table>>.list();\n}\n',
]
T[("hardcoded_secret", "javascript", 0)] = [
    'const apiKey = process.env.API_KEY;\n\nfunction <<fn>>() {\n  return fetch("https://api.example.com/<<table>>", { headers: { Authorization: apiKey } });\n}\n',
    'function <<fn>>() {\n  const password = process.env.DB_PASSWORD;\n  return mysql.createConnection({ host: "localhost", user: "admin", password });\n}\n',
    'const config = {\n  dbPassword: process.env.DB_PASSWORD,\n  host: "localhost",\n};\n\nfunction <<fn>>() {\n  return connect(config);\n}\n',
    'function <<fn>>() {\n  const client = new Client({ token: process.env.SERVICE_TOKEN });\n  return client.<<table>>.list();\n}\n',
]

# ---------- Broken authentication ----------
T[("broken_authentication", "python", 1)] = [
    'import jwt\n\ndef <<fn>>(<<var>>):\n    return jwt.decode(<<var>>, options={"verify_signature": False})\n',
    'def <<fn>>(user, <<var>>):\n    if user.password == <<var>>:\n        return True\n    return False\n',
    'import hashlib\n\ndef <<fn>>(user, <<var>>):\n    return user.password_hash == hashlib.md5(<<var>>.encode()).hexdigest()\n',
    'import jwt\n\ndef <<fn>>(<<var>>):\n    return jwt.decode(<<var>>, "", algorithms=["none"])\n',
]
T[("broken_authentication", "python", 0)] = [
    'import jwt\n\ndef <<fn>>(<<var>>):\n    return jwt.decode(<<var>>, SECRET_KEY, algorithms=["HS256"])\n',
    'from werkzeug.security import check_password_hash\n\ndef <<fn>>(user, <<var>>):\n    return check_password_hash(user.password_hash, <<var>>)\n',
    'import bcrypt\n\ndef <<fn>>(user, <<var>>):\n    return bcrypt.checkpw(<<var>>.encode(), user.password_hash)\n',
    'import jwt\n\ndef <<fn>>(<<var>>):\n    return jwt.decode(<<var>>, PUBLIC_KEY, algorithms=["RS256"])\n',
]
T[("broken_authentication", "javascript", 1)] = [
    'const jwt = require("jsonwebtoken");\n\nfunction <<fn>>(<<var>>) {\n  return jwt.decode(<<var>>);\n}\n',
    'function <<fn>>(user, <<var>>) {\n  if (user.password === <<var>>) {\n    return true;\n  }\n  return false;\n}\n',
    'const crypto = require("crypto");\n\nfunction <<fn>>(user, <<var>>) {\n  return user.hash === crypto.createHash("md5").update(<<var>>).digest("hex");\n}\n',
    'const jwt = require("jsonwebtoken");\n\nfunction <<fn>>(<<var>>) {\n  return jwt.verify(<<var>>, "", { algorithms: ["none"] });\n}\n',
]
T[("broken_authentication", "javascript", 0)] = [
    'const jwt = require("jsonwebtoken");\n\nfunction <<fn>>(<<var>>) {\n  return jwt.verify(<<var>>, process.env.JWT_SECRET, { algorithms: ["HS256"] });\n}\n',
    'const bcrypt = require("bcrypt");\n\nasync function <<fn>>(user, <<var>>) {\n  return bcrypt.compare(<<var>>, user.passwordHash);\n}\n',
    'const argon2 = require("argon2");\n\nasync function <<fn>>(user, <<var>>) {\n  return argon2.verify(user.passwordHash, <<var>>);\n}\n',
    'const jwt = require("jsonwebtoken");\n\nfunction <<fn>>(<<var>>) {\n  return jwt.verify(<<var>>, process.env.PUBLIC_KEY, { algorithms: ["RS256"] });\n}\n',
]

FN_WORDS = ["get", "find", "load", "fetch", "check", "handle", "update", "show", "render", "verify", "lookup", "read"]
FN_NOUNS = ["user", "order", "account", "profile", "invoice", "session", "report", "comment", "item", "customer", "ticket"]
VARS = ["name", "user_id", "email", "q", "term", "value", "token", "pw", "city", "title", "text", "data", "param"]
TABLES = ["users", "orders", "accounts", "items", "posts", "comments", "reports", "tickets", "products", "sessions"]
COLS = ["name", "email", "id", "username", "status", "title", "city", "owner"]
PY_FILLER = ["    # TODO: add caching later", "    attempts = 0", "    # keep this simple for now", "    debug = False"]
JS_FILLER = ["  // TODO: add caching later", "  const started = Date.now();", "  // keep this simple for now", "  let attempts = 0;"]


def make_secret(rng):
    prefix = rng.choice(["sk_live_", "key_", "ghp_", "AKIA", "pw_", "tok_", ""])
    body = "".join(rng.choice(string.ascii_letters + string.digits) for _ in range(rng.randint(14, 28)))
    return prefix + body


def fill(template, language, rng):
    fn = f"{rng.choice(FN_WORDS)}_{rng.choice(FN_NOUNS)}"
    if language == "javascript":
        parts = fn.split("_")
        fn = parts[0] + parts[1].capitalize()
    var = rng.choice(VARS)
    text = template
    for key, value in {
        "<<fn>>": fn,
        "<<var>>": var,
        "<<table>>": rng.choice(TABLES),
        "<<col>>": rng.choice(COLS),
        "<<secret>>": make_secret(rng),
    }.items():
        text = text.replace(key, value)
    # Sometimes add a harmless comment or variable so samples are not all identical
    if rng.random() < 0.5:
        filler = rng.choice(PY_FILLER if language == "python" else JS_FILLER)
        lines = text.split("\n")
        # Put it right after the line that opens a function body (not an object literal)
        for i, line in enumerate(lines):
            opens_function = line.startswith(("def ", "function ", "async function "))
            if opens_function and (line.rstrip().endswith(":") or line.rstrip().endswith("{")):
                lines.insert(i + 1, filler)
                break
        text = "\n".join(lines)
    return text


def build_rows(rng):
    rows = []
    for (cls, language, label), variants in T.items():
        for variant_index, template in enumerate(variants):
            for _ in range(PER_GROUP // len(variants)):
                rows.append(
                    {
                        "code": fill(template, language, rng),
                        "label": label,
                        "category": cls,
                        "lang": language,
                        "variant": variant_index,
                    }
                )
    return rows


def write_csv(path, rows):
    fields = ["code", "label", "category", "lang", "variant"]
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    rng = random.Random(SEED)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = build_rows(rng)

    # Random split: every template variant shows up in train, val and test.
    shuffled = rows[:]
    rng.shuffle(shuffled)
    n = len(shuffled)
    cut1, cut2 = int(n * 0.8), int(n * 0.9)
    random_split = {"train": shuffled[:cut1], "val": shuffled[cut1:cut2], "test": shuffled[cut2:]}

    # Held-out split: variant 3 only in test, variant 2 only in val.
    held = {"train": [], "val": [], "test": []}
    for row in rows:
        if row["variant"] == 3:
            held["test"].append(row)
        elif row["variant"] == 2:
            held["val"].append(row)
        else:
            held["train"].append(row)
    for part in held.values():
        rng.shuffle(part)

    for name, split in (("random", random_split), ("heldout", held)):
        for part, data in split.items():
            write_csv(OUT_DIR / f"{name}_{part}.csv", data)
            vuln = sum(r["label"] for r in data)
            print(f"{name}_{part}: {len(data)} rows, {vuln} vulnerable")


if __name__ == "__main__":
    main()
