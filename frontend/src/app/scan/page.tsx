"use client";

import { useState } from "react";
import dynamic from "next/dynamic";
import Link from "next/link";
import FindingsList from "@/components/FindingsList";
import IssueCard from "@/components/IssueCard";
import MlOpinion from "@/components/MlOpinion";
import { get, post, ApiError } from "@/lib/api";
import type { Issue } from "@/types/learning";
import type { Language, ScanResponse } from "@/types/scan";
import Navbar from "@/components/Navbar";

const CodeEditor = dynamic(() => import("@/components/CodeEditor"), { ssr: false });

const DEFAULT_CODE: Record<Language, string> = {
  python:
    'import sqlite3\n\npassword = "hunter2hunter2"\n\n\ndef find_user(conn, name):\n    cur = conn.cursor()\n    cur.execute("SELECT * FROM users WHERE name = \'" + name + "\'")\n    return cur.fetchone()\n',
  javascript:
    'const password = "hunter2hunter2";\n\nfunction show(el, name) {\n  el.innerHTML = "Hello, " + name;\n}\n',
};

export default function ScanPage() {
  const [language, setLanguage] = useState<Language>("python");
  const [code, setCode] = useState(DEFAULT_CODE.python);
  const [result, setResult] = useState<ScanResponse | null>(null);
  const [issues, setIssues] = useState<Issue[]>([]);
  const [needLogin, setNeedLogin] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function handleLanguageChange(next: Language) {
    setLanguage(next);
    setCode(DEFAULT_CODE[next]);
    setResult(null);
    setIssues([]);
    setNeedLogin(false);
  }

  async function handleScan() {
    setLoading(true);
    setError(null);
    setIssues([]);
    setNeedLogin(false);
    try {
      const response = await post<ScanResponse>("/scan", { code, language });
      setResult(response);
      try {
        setIssues(await get<Issue[]>(`/scans/${response.scan_id}/issues`));
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) {
          setNeedLogin(true);
        } else {
          setError(err instanceof ApiError ? err.message : "Could not load the issue list");
        }
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  const unfinished = result
    ? Object.entries(result.detectors).filter(([, status]) => status !== "ok")
    : [];

  return (
    <main className="scenic-page scan-page">
      <section className="scenic-card scan-scene">
        <div className="scenic-art" aria-hidden="true" />
        <div className="scenic-overlay scan-overlay" aria-hidden="true" />
        <Navbar variant="scenic" />
        <div className="scan-content">
          <div className="scan-heading-row">
            <div>
              <p className="scene-kicker">CODE ANALYSIS / SECURITY WORKSPACE</p>
              <h1>Scan your <em>code.</em></h1>
              <p className="scan-subtitle">Find vulnerabilities before they find you.</p>
            </div>
            <div className="language-switch" aria-label="Choose programming language">
              <button onClick={() => handleLanguageChange("python")} className={language === "python" ? "chosen" : ""}>Python</button>
              <button onClick={() => handleLanguageChange("javascript")} className={language === "javascript" ? "chosen" : ""}>JavaScript</button>
            </div>
          </div>
          <div className="editor-shell">
            <div className="editor-topbar">
              <span className="editor-dots"><i /> <i /> <i /></span>
              <span className="editor-file">{language === "python" ? "main.py" : "main.js"}</span>
              <button onClick={handleScan} disabled={loading} className="editor-run" aria-label="Run security scan"><span aria-hidden="true">▶</span>{loading ? "Scanning…" : "Run scan"}</button>
            </div>
            <CodeEditor value={code} language={language} onChange={setCode} />
          </div>
          <div className="scan-actions-row">
            <span className="scan-assurance"><b /> Your code is analyzed by multiple security checks</span>
          </div>
          {error && <p className="scan-alert error-alert">{error}</p>}
          {unfinished.length > 0 && <p className="scan-alert warning-alert">Some checks did not finish ({unfinished.map(([name, status]) => `${name}: ${status}`).join(", ")}). This scan may have missed issues. Try scanning again.</p>}
          {result && needLogin && <p className="scan-alert"> <Link href="/login">Log in</Link> or <Link href="/register">register</Link> to get explanations, practice exercises and track your progress.</p>}
          {result && issues.length > 0 && <div className="scan-results"><h2>Detected issues <span>{issues.length}</span></h2><div className="flex flex-col gap-4">{issues.map((issue) => <IssueCard key={issue.index} scanId={result.scan_id} issue={issue} />)}</div></div>}
          {result && !needLogin && issues.length === 0 && result.findings.length === 0 && unfinished.length === 0 && <p className="scan-alert">No issues found by the detectors.</p>}
          {result?.ml && <MlOpinion ml={result.ml} />}
          <details className="raw-output"><summary>Raw detector output</summary><div className="mt-3"><FindingsList findings={result?.findings ?? []} /></div></details>
        </div>
        <div className="scene-footer"><span>VULNSCOPE / LIVE SCANNER</span><span>PYTHON · JAVASCRIPT · SECURITY</span></div>
      </section>
    </main>
  );
}
