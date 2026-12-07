"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ApiError, get } from "@/lib/api";
import { normaliseSeverity, severityLabel, worst, type Severity } from "@/lib/severity";
import { firstNameFromEmail } from "@/lib/user";
import type { Me } from "@/types/auth";
import type {
  ExerciseSummary,
  Issue,
  MyScan,
  MyStats,
  ProgressResponse,
} from "@/types/learning";

const CLASS_LABELS: Record<string, string> = {
  sql_injection: "SQL injection",
  xss: "Cross-site scripting (XSS)",
  hardcoded_secret: "Hardcoded secret",
  broken_authentication: "Broken authentication",
};

function labelFor(cls: string): string {
  return CLASS_LABELS[cls] ?? cls.replace(/_/g, " ");
}

function parseDate(value: string): Date | null {
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? null : d;
}

function formatWhen(value: string): { main: string; sub: string } {
  const d = parseDate(value);
  if (!d) return { main: value, sub: "" };
  const today = new Date();
  const sameDay = d.toDateString() === today.toDateString();
  const time = d.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
  const date = d.toLocaleDateString([], { day: "numeric", month: "short", year: "numeric" });
  return { main: sameDay ? `Today, ${time}` : `${date}, ${time}`, sub: sameDay ? date : "" };
}

function greeting(): string {
  const h = new Date().getHours();
  if (h < 12) return "Good morning";
  if (h < 18) return "Good afternoon";
  return "Good evening";
}

const BAR_COLOUR: Record<Severity, string> = {
  critical: "#8A1538",
  high: "#E07B39",
  medium: "#C9962B",
  low: "#5B9A6B",
};

function SeverityBadge({ severity }: { severity: Severity }) {
  return <span className={`pill sev-${severity}`}>{severityLabel(severity)}</span>;
}

export default function DashboardPage() {
  const [stats, setStats] = useState<MyStats | null>(null);
  const [scans, setScans] = useState<MyScan[]>([]);
  const [me, setMe] = useState<Me | null>(null);
  const [progress, setProgress] = useState<ProgressResponse | null>(null);
  const [exercises, setExercises] = useState<ExerciseSummary[]>([]);
  const [latestIssues, setLatestIssues] = useState<Issue[] | null>(null);
  const [needsLogin, setNeedsLogin] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const [s, list] = await Promise.all([
          get<MyStats>("/me/stats"),
          get<MyScan[]>("/me/scans?limit=20"),
        ]);
        setStats(s);
        setScans(Array.isArray(list) ? list : []);

        // Extra, optional data: a failure here must never break the page.
        const latest = Array.isArray(list) ? list[0] : undefined;
        const [who, prog, ex, iss] = await Promise.allSettled([
          get<Me>("/auth/me"),
          get<ProgressResponse>("/me/progress"),
          get<ExerciseSummary[]>("/exercises"),
          latest ? get<Issue[]>(`/scans/${latest.scan_id}/issues`) : Promise.resolve(null),
        ]);
        if (who.status === "fulfilled" && who.value && "email" in who.value) setMe(who.value);
        if (prog.status === "fulfilled" && prog.value && "exercises_total" in prog.value) setProgress(prog.value);
        if (ex.status === "fulfilled" && Array.isArray(ex.value)) setExercises(ex.value);
        if (iss.status === "fulfilled" && Array.isArray(iss.value)) setLatestIssues(iss.value);
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) {
          setNeedsLogin(true);
        } else {
          setError(err instanceof ApiError ? err.message : "Could not load your dashboard");
        }
      } finally {
        setLoaded(true);
      }
    }
    load();
  }, []);

  if (!loaded) {
    return (
      <main className="page-shell">
        <p className="muted">Loading your dashboard…</p>
      </main>
    );
  }

  if (needsLogin) {
    return (
      <main className="page-shell">
        <div className="card">
          <h1 className="text-3xl font-black">Your dashboard</h1>
          <p className="muted mt-3">
            Please{" "}
            <Link href="/login" className="page-link">
              log in
            </Link>{" "}
            to see your scan history.
          </p>
        </div>
      </main>
    );
  }

  if (error || !stats) {
    return (
      <main className="page-shell">
        <h1 className="mb-4 text-3xl font-black">Your dashboard</h1>
        <p className="notice notice-error">{error ?? "Could not load your dashboard"}</p>
      </main>
    );
  }

  const classEntries = Object.entries(stats.issues_by_class).sort((a, b) => b[1] - a[1]);
  const maxCount = Math.max(1, ...classEntries.map(([, n]) => n));
  const latest = scans[0];

  // Severity comes from the scanner for the issues of the latest scan only.
  const severityByClass: Record<string, Severity> = {};
  let highCount: number | null = null;
  if (latestIssues) {
    highCount = 0;
    for (const issue of latestIssues) {
      const sev = normaliseSeverity(issue.severity);
      if (!sev) continue;
      severityByClass[issue.vulnerability_class] =
        worst(severityByClass[issue.vulnerability_class] ?? null, sev) ?? sev;
      if (sev === "high" || sev === "critical") highCount += 1;
    }
  }

  const name = firstNameFromEmail(me?.email);
  const doneCount = exercises.length ? exercises.filter((e) => e.completed).length : progress?.exercises_completed ?? null;
  const totalCount = exercises.length ? exercises.length : progress?.exercises_total ?? null;

  const focusClass = stats.repeated_mistakes[0]?.vulnerability_class ?? classEntries[0]?.[0] ?? null;
  const todo = exercises.filter((e) => !e.completed);
  const recommended = [
    ...todo.filter((e) => e.vulnerability_class === focusClass),
    ...todo.filter((e) => e.vulnerability_class !== focusClass),
  ].slice(0, 2);

  const showFileColumn = scans.some((s) => s.filename);

  let lead: string;
  if (stats.scans_count === 0) lead = "Run your first scan and your results will show up here.";
  else if (latest) {
    const n = latest.issue_count;
    lead = `${n} ${n === 1 ? "issue" : "issues"} found in your last scan.`;
    if (highCount) lead += " Fix the high-severity ones first.";
  } else lead = "";

  return (
    <main className="page-shell space-y-5">
      <section className="dash-hero">
        <div className="dash-hero-text">
          <p className="dash-kicker">SECURITY OVERVIEW</p>
          <h1>
            {greeting()}, {name || "there"}.
          </h1>
          <p>{lead}</p>
        </div>
        <div className="dash-hero-actions">
          <Link href="/scan" className="btn btn-light">
            + New scan
          </Link>
          <Link href="/practice" className="btn btn-dark">
            Continue practice
          </Link>
        </div>
      </section>

      <section className="dash-stats" aria-label="Summary">
        <div className="card">
          <p className="stat-label">Total scans</p>
          <p className="stat-value">{stats.scans_count}</p>
          <p className="stat-sub">
            {latest ? `Last: ${formatWhen(latest.created_at).main}` : "No scans yet"}
          </p>
        </div>
        <div className="card">
          <p className="stat-label">Issues found</p>
          <p className="stat-value">{stats.issues_total}</p>
          <p className="stat-sub">
            Across {stats.scans_count} {stats.scans_count === 1 ? "scan" : "scans"}
          </p>
        </div>
        <div className="card card--accent">
          <p className="stat-label">High severity (last scan)</p>
          <p className="stat-value">
            {highCount === null ? "—" : highCount}
            {highCount !== null && latest && <small> / {latest.issue_count}</small>}
          </p>
          <p className="stat-sub">{highCount ? "Fix these before shipping" : "Nothing high-severity"}</p>
        </div>
        <div className="card">
          <p className="stat-label">Practice progress</p>
          <p className="stat-value">
            {doneCount === null ? "—" : doneCount}
            {totalCount !== null && <small> / {totalCount}</small>}
          </p>
          {doneCount !== null && totalCount ? (
            <div className="bar" role="progressbar" aria-valuemin={0} aria-valuemax={totalCount} aria-valuenow={doneCount} aria-label="Practice progress">
              <span style={{ width: `${(doneCount / totalCount) * 100}%` }} />
            </div>
          ) : null}
        </div>
      </section>

      {stats.scans_count === 0 && (
        <p className="card muted">
          You have no scans yet.{" "}
          <Link href="/scan" className="page-link">
            Scan some code
          </Link>{" "}
          and your history will appear here.
        </p>
      )}

      {stats.repeated_mistakes.length > 0 && (
        <section className="card">
          <h2 className="section-title">Mistakes you keep repeating</h2>
          <p className="muted mt-1 text-sm">
            These problem types showed up in two or more of your separate scans.
          </p>
          <ul className="mt-4 space-y-2">
            {stats.repeated_mistakes.map((m) => (
              <li key={m.vulnerability_class} className="repeat-row">
                <span className="font-bold">{m.label}</span>
                <span className="text-sm">
                  in {m.scans_affected} scans · {m.issues_total} issues
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}

      {(classEntries.length > 0 || recommended.length > 0) && (
        <div className="dash-two">
          {classEntries.length > 0 && (
            <section className="card">
              <div className="flex items-baseline justify-between">
                <h2 className="section-title">Issues by type</h2>
                <span className="muted text-sm">{stats.issues_total} total</span>
              </div>
              <ul className="mt-5 space-y-5">
                {classEntries.map(([cls, count]) => {
                  const sev = severityByClass[cls];
                  return (
                    <li key={cls}>
                      <div className="flex items-center justify-between gap-3">
                        <span className="flex flex-wrap items-center gap-2 font-bold">
                          {labelFor(cls)}
                          {sev && <SeverityBadge severity={sev} />}
                        </span>
                        <span className="font-black">{count}</span>
                      </div>
                      <div className="bar bar--thick mt-2">
                        <span
                          style={{
                            width: `${(count / maxCount) * 100}%`,
                            background: sev ? BAR_COLOUR[sev] : "var(--rose)",
                          }}
                        />
                      </div>
                    </li>
                  );
                })}
              </ul>
              <p className="muted mt-5 text-xs">
                Bar length = share of all your issues. Severity badges describe your latest scan only.
              </p>
            </section>
          )}

          {recommended.length > 0 && (
            <section className="card card--dark">
              <h2 className="section-title">Recommended for you</h2>
              <p className="rec-lead">
                {focusClass
                  ? `Your scans found ${labelFor(focusClass)}. Practise fixing it:`
                  : "Start with these exercises:"}
              </p>
              <ul className="mt-4 space-y-3">
                {recommended.map((e) => (
                  <li key={e.id}>
                    <Link href={`/practice?ex=${encodeURIComponent(e.id)}`} className="rec-item">
                      <span>
                        <strong>{e.title}</strong>
                        <small>
                          {e.label} · {e.language === "python" ? "Python" : "JavaScript"}
                        </small>
                      </span>
                      <span aria-hidden="true">›</span>
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>
      )}

      {scans.length > 0 && (
        <section className="card">
          <h2 className="section-title">Recent scans</h2>
          <div className="mt-4 overflow-x-auto">
            <table className="dash-table">
              <thead>
                <tr>
                  <th>When</th>
                  {showFileColumn && <th>File</th>}
                  <th>Language</th>
                  <th>Issues</th>
                  <th>Types</th>
                </tr>
              </thead>
              <tbody>
                {scans.map((s) => {
                  const when = formatWhen(s.created_at);
                  const types = Object.keys(s.issues_by_class);
                  return (
                    <tr key={s.scan_id}>
                      <td>
                        <strong>{when.main}</strong>
                        {when.sub && <span className="muted block text-xs">{when.sub}</span>}
                      </td>
                      {showFileColumn && <td className="font-mono text-sm">{s.filename ?? "—"}</td>}
                      <td>
                        <span className="pill pill-lang capitalize">{s.language}</span>
                      </td>
                      <td className="font-black">{s.issue_count}</td>
                      <td>
                        {types.length === 0 ? (
                          <span className="muted">none found</span>
                        ) : (
                          <span className="flex flex-wrap gap-2">
                            {types.map((cls) => (
                              <span key={cls} className="pill pill-class">
                                {labelFor(cls)} ({s.issues_by_class[cls]})
                              </span>
                            ))}
                          </span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </main>
  );
}
