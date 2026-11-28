import json
import shutil
import subprocess

import pytest

from app.detectors import semgrep_detector  # also switches off Semgrep's version check

pytestmark = pytest.mark.skipif(shutil.which("semgrep") is None, reason="semgrep is not installed")

RULES = [str(semgrep_detector.CUSTOM_RULES_FILE), str(semgrep_detector.AUTH_RULES_FILE)]


def scan(tmp_path, name, code):
    path = tmp_path / name
    path.write_text(code, encoding="utf-8")
    command = ["semgrep", "--metrics=off", "--json", "--quiet"]
    for rules in RULES:
        command += ["--config", rules]
    done = subprocess.run(command + [str(path)], capture_output=True, text=True, timeout=120)
    results = json.loads(done.stdout)["results"]
    return [(item["check_id"].split(".")[-1], item["start"]["line"]) for item in results]


def test_javascript_secret_in_a_config_object_is_found_on_its_own_line(tmp_path):
    code = 'module.exports = {\n    port: 4000,\n    cookieSecret: "session_cookie_secret_key_here",\n};\n'
    assert ("vulnscope-hardcoded-secret-javascript-property", 3) in scan(tmp_path, "config.js", code)


def test_javascript_object_values_that_are_not_secrets_are_left_alone(tmp_path):
    code = (
        "module.exports = {\n"
        '    cookieSecret: process.env.COOKIE_SECRET,\n'
        '    title: "a perfectly ordinary long title",\n'
        '    tokenType: "x",\n'
        "};\n"
    )
    names = [name for name, _ in scan(tmp_path, "config.js", code)]
    assert "vulnscope-hardcoded-secret-javascript-property" not in names


def test_python_jwt_decode_with_verify_false_is_found(tmp_path):
    code = "import jwt\n\n\ndef read(token):\n    return jwt.decode(token, verify=False)\n"
    assert ("vulnscope-unverified-jwt-python-legacy", 5) in scan(tmp_path, "auth.py", code)


def test_python_jwt_decode_with_verification_on_is_left_alone(tmp_path):
    code = 'import jwt\n\n\ndef read(token, key):\n    return jwt.decode(token, key, algorithms=["HS256"], verify=True)\n'
    names = [name for name, _ in scan(tmp_path, "auth.py", code)]
    assert "vulnscope-unverified-jwt-python-legacy" not in names
