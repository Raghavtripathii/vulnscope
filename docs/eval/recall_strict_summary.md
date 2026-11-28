# Recall on public vulnerable apps

Labels: 28. Scored: 28. Files skipped: 0.

| Group | Detected |
|---|---|
| all | 19/28 = 68% (95% CI 49-82%) |
| broader/broken_authentication | 0/7 = 0% (95% CI 0-35%) |
| class=broken_authentication | 1/8 = 12% (95% CI 2-47%) |
| class=hardcoded_secret | 15/16 = 94% (95% CI 72-99%) |
| class=sql_injection | 2/2 = 100% (95% CI 34-100%) |
| class=xss | 1/2 = 50% (95% CI 9-91%) |
| core/broken_authentication | 1/1 = 100% (95% CI 21-100%) |
| core/hardcoded_secret | 15/16 = 94% (95% CI 72-99%) |
| core/sql_injection | 2/2 = 100% (95% CI 34-100%) |
| core/xss | 1/2 = 50% (95% CI 9-91%) |
| tier=broader | 0/7 = 0% (95% CI 0-35%) |
| tier=core | 19/21 = 90% (95% CI 71-97%) |

## Missed labels

- ng-auth-plaintext-password (broken_authentication, broader, source=author) NodeGoat/app/data/user-dao.js:25
- ng-auth-plaintext-compare (broken_authentication, broader, source=author) NodeGoat/app/data/user-dao.js:60
- ng-auth-no-session-regen (broken_authentication, broader, source=author) NodeGoat/app/routes/session.js:104
- ng-secret-crypto (hardcoded_secret, core, source=reviewer) NodeGoat/config/env/all.js:9
- vfa-xss-error (xss, core, source=reviewer) Vulnerable-Flask-App/app/app.py:271
- pg-auth-unsigned-session (broken_authentication, broader, source=author) pygoat/dockerized_labs/auth_failure_lab/app.py:187
- pg-auth-weak-passwords (broken_authentication, broader, source=author) pygoat/dockerized_labs/broken_auth_lab/app.py:19
- pg-auth-plaintext-compare (broken_authentication, broader, source=author) pygoat/dockerized_labs/broken_auth_lab/app.py:52
- pg-auth-insecure-session (broken_authentication, broader, source=author) pygoat/dockerized_labs/broken_auth_lab/app.py:57

Issues that matched no label (need manual review, not counted as false positives): 77

Limits: the labels are hand-made and not exhaustive; 'detected' means the right class within 0 lines, not that the explanation or fix is right; 3 apps, one run.
