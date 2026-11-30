# Hand-written check set results

Snippets scored: 64

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Rules only | 0.844 | 0.923 | 0.750 | 0.828 |
| Logistic regression only | 0.781 | 0.725 | 0.906 | 0.806 |
| CodeBERT only | 0.812 | 0.794 | 0.844 | 0.818 |
| Hybrid (live soft vote) | 0.828 | 0.800 | 0.875 | 0.836 |

Hybrid counts: TP=28 FP=7 FN=4 TN=25

## Hybrid accuracy by category

| Category | Accuracy |
|---|---|
| broken_authentication | 0.750 |
| hardcoded_secret | 0.875 |
| sql_injection | 0.875 |
| xss | 0.812 |

## Hybrid mistakes (11)

| Expected | Category | Rules | LR | CodeBERT | Hybrid | First line |
|---|---|---|---|---|---|---|
| vulnerable | sql_injection | 0 | 0.41 | 0.00 | 0.14 | `app.get("/user", (req, res) => {` |
| safe | sql_injection | 1 | 0.86 | 0.17 | 0.68 | `ALLOWED_COLUMNS = {"name", "email", "created_at"}` |
| safe | xss | 0 | 0.78 | 0.77 | 0.52 | `app.get("/hello", (req, res) => {` |
| safe | xss | 0 | 1.00 | 1.00 | 0.67 | `function setTitle(el) {` |
| safe | xss | 0 | 0.82 | 1.00 | 0.61 | `def slugify(title):` |
| safe | hardcoded_secret | 0 | 0.98 | 1.00 | 0.66 | `def get_headers(token):` |
| safe | hardcoded_secret | 0 | 0.59 | 0.96 | 0.52 | `function validatePassword(password) {` |
| vulnerable | broken_authentication | 0 | 0.05 | 0.00 | 0.02 | `def check_login(db, username, password):` |
| vulnerable | broken_authentication | 1 | 0.04 | 0.01 | 0.35 | `import random` |
| vulnerable | broken_authentication | 0 | 0.76 | 0.00 | 0.25 | `function createSessionId() {` |
| safe | broken_authentication | 0 | 0.94 | 1.00 | 0.65 | `const crypto = require("crypto");` |