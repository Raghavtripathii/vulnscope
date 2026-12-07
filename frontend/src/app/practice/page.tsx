"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import CodeEditor from "@/components/CodeEditor";
import { ApiError, get, post } from "@/lib/api";
import type { AttemptResponse, ExerciseDetail, ExerciseSummary } from "@/types/learning";

function StatusIcon({ state }: { state: "done" | "current" | "todo" }) {
  if (state === "done") {
    return (
      <span className="ex-icon ex-icon--done" aria-label="Completed" role="img">
        ✓
      </span>
    );
  }
  return <span className={`ex-icon ex-icon--${state}`} aria-label={state === "current" ? "Open now" : "Not done yet"} role="img" />;
}

function PracticeContent() {
  const [exercises, setExercises] = useState<ExerciseSummary[]>([]);
  const [needsLogin, setNeedsLogin] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [loaded, setLoaded] = useState(false);

  const [selected, setSelected] = useState<ExerciseDetail | null>(null);
  const [code, setCode] = useState("");
  const [showHint, setShowHint] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<AttemptResponse | null>(null);
  const [flaggedLine, setFlaggedLine] = useState<number | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [collapsed, setCollapsed] = useState<Set<string>>(new Set());
  const opened = useRef(false);

  const refresh = useCallback(async () => {
    try {
      const list = await get<ExerciseSummary[]>("/exercises");
      setExercises(list);
      setNeedsLogin(false);
      setLoadError(null);
      return list;
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        setNeedsLogin(true);
      } else {
        setLoadError(err instanceof ApiError ? err.message : "Could not load exercises");
      }
      return null;
    } finally {
      setLoaded(true);
    }
  }, []);

  const openExercise = useCallback(async (id: string) => {
    setResult(null);
    setFlaggedLine(null);
    setSubmitError(null);
    setShowHint(false);
    try {
      const detail = await get<ExerciseDetail>(`/exercises/${id}`);
      setSelected(detail);
      setCode(detail.vulnerable_code);
      // keep the group of the open exercise expanded
      setCollapsed((prev) => {
        if (!prev.has(detail.vulnerability_class)) return prev;
        const next = new Set(prev);
        next.delete(detail.vulnerability_class);
        return next;
      });
    } catch (err) {
      setSubmitError(err instanceof ApiError ? err.message : "Could not open the exercise");
    }
  }, []);

  useEffect(() => {
    async function init() {
      const list = await refresh();
      if (!list || list.length === 0 || opened.current) return;
      opened.current = true;
      // Open the exercise named in the link (?ex=...), else the first unfinished one.
      const wanted = new URLSearchParams(window.location.search).get("ex");
      const target =
        list.find((e) => e.id === wanted) ?? list.find((e) => !e.completed) ?? list[0];
      const open = target.vulnerability_class;
      setCollapsed(new Set(list.map((e) => e.vulnerability_class).filter((c) => c !== open)));
      await openExercise(target.id);
    }
    init();
  }, [refresh, openExercise]);

  async function handleSubmit() {
    if (!selected) return;
    setSubmitting(true);
    setSubmitError(null);
    setResult(null);
    setFlaggedLine(null);
    try {
      const outcome = await post<AttemptResponse>(`/exercises/${selected.id}/attempt`, { code });
      setResult(outcome);
      if (!outcome.passed) {
        const first = outcome.remaining.find((r) => r.line_number !== null);
        setFlaggedLine(first?.line_number ?? null);
      }
      refresh();
    } catch (err) {
      if (err instanceof ApiError && err.status === 503) {
        setSubmitError(
          "The checker could not finish this time (a scanner timed out). Nothing was recorded. Please try again."
        );
      } else {
        setSubmitError(err instanceof ApiError ? err.message : "Something went wrong");
      }
    } finally {
      setSubmitting(false);
    }
  }

  function toggle(cls: string) {
    setCollapsed((prev) => {
      const next = new Set(prev);
      if (next.has(cls)) next.delete(cls);
      else next.add(cls);
      return next;
    });
  }

  if (!loaded) {
    return <p className="muted">Loading exercises…</p>;
  }

  if (needsLogin) {
    return (
      <div className="card">
        <h1 className="text-3xl font-black">Practice</h1>
        <p className="muted mt-3">
          Please{" "}
          <Link href="/login" className="page-link">
            log in
          </Link>{" "}
          to practice. Your progress is saved to your account.
        </p>
      </div>
    );
  }

  if (loadError) {
    return (
      <div>
        <h1 className="mb-4 text-3xl font-black">Practice</h1>
        <p className="notice notice-error">{loadError}</p>
      </div>
    );
  }

  // Counts and the total all come from the same list, so they can never disagree.
  const classes = Array.from(new Set(exercises.map((e) => e.vulnerability_class)));
  const doneTotal = exercises.filter((e) => e.completed).length;
  const ext = selected?.language === "python" ? "py" : "js";

  return (
    <div className="practice-grid">
      <aside className="practice-side" aria-label="Exercises">
        <h1>Practice</h1>
        <div className="side-progress">
          <span>Your progress</span>
          <strong>
            {doneTotal} of {exercises.length} done
          </strong>
        </div>
        <div className="bar side-bar" aria-hidden="true">
          <span style={{ width: `${exercises.length ? (doneTotal / exercises.length) * 100 : 0}%` }} />
        </div>

        {classes.map((cls) => {
          const items = exercises.filter((e) => e.vulnerability_class === cls);
          const done = items.filter((e) => e.completed).length;
          const isOpen = !collapsed.has(cls);
          return (
            <div key={cls} className="side-group">
              <button
                type="button"
                className="side-group-head"
                aria-expanded={isOpen}
                onClick={() => toggle(cls)}
              >
                <span>{items[0].label}</span>
                <span>
                  {done} / {items.length} <i aria-hidden="true">{isOpen ? "▴" : "▾"}</i>
                </span>
              </button>
              {isOpen && (
                <ul>
                  {items.map((e) => {
                    const state = e.completed ? "done" : selected?.id === e.id ? "current" : "todo";
                    return (
                      <li key={e.id}>
                        <button
                          type="button"
                          onClick={() => openExercise(e.id)}
                          className={`side-item${selected?.id === e.id ? " side-item--on" : ""}`}
                          aria-current={selected?.id === e.id ? "true" : undefined}
                        >
                          <StatusIcon state={state} />
                          <span className="side-item-title">{e.title}</span>
                          <span className="side-lang">{e.language === "python" ? "PY" : "JS"}</span>
                        </button>
                      </li>
                    );
                  })}
                </ul>
              )}
            </div>
          );
        })}
      </aside>

      <section className="practice-main">
        {!selected && !submitError && <p className="card muted">Loading the first exercise…</p>}
        {!selected && submitError && <p className="notice notice-error">{submitError}</p>}

        {selected && (
          <>
            <div className="card">
              <div className="flex flex-wrap gap-2">
                <span className="pill pill-class">{selected.label}</span>
                <span className="pill pill-lang">{selected.language === "python" ? "Python" : "JavaScript"}</span>
              </div>
              <h2 className="mt-3 text-3xl font-black tracking-tight">{selected.title}</h2>
              <p className="muted mt-2">{selected.scenario}</p>
            </div>

            <div className="practice-editor">
              <div className="practice-editor-bar">
                <span>solution.{ext}</span>
                {flaggedLine !== null && <span className="flag-note">Line {flaggedLine} flagged</span>}
              </div>
              <CodeEditor
                value={code}
                language={selected.language}
                onChange={setCode}
                highlightLine={flaggedLine}
                height="min(22rem, 60vh)"
              />
              <div className="practice-actions">
                <div className="flex flex-wrap gap-3">
                  <button type="button" onClick={() => setShowHint((v) => !v)} className="btn btn-ghost-dark">
                    {showHint ? "Hide hint" : "Show hint"}
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setCode(selected.vulnerable_code);
                      setResult(null);
                      setFlaggedLine(null);
                    }}
                    className="btn btn-ghost-dark"
                  >
                    Reset code
                  </button>
                </div>
                <button
                  type="button"
                  onClick={handleSubmit}
                  disabled={submitting || code.trim() === ""}
                  className="btn btn-peach"
                >
                  {submitting ? "Checking…" : "Check my fix"}
                </button>
              </div>
            </div>

            {showHint && <p className="notice notice-info">{selected.hint}</p>}

            {submitError && <p className="notice notice-error">{submitError}</p>}

            {result && result.passed && (
              <div className="result result--pass" role="status">
                <span className="result-icon" aria-hidden="true">✓</span>
                <div className="min-w-0">
                  <p className="result-title">Passed. The scanners no longer flag this problem.</p>
                  <p className="muted mt-1 text-sm">
                    Passing means no scanner reports this issue any more. It does not prove the code is
                    perfectly safe.
                  </p>
                  {result.reference_fix && (
                    <>
                      <p className="mt-4 text-sm font-bold">One reference solution</p>
                      <pre className="result-code">{result.reference_fix}</pre>
                    </>
                  )}
                </div>
              </div>
            )}

            {result && !result.passed && (
              <div className="result result--fail" role="status">
                <span className="result-icon" aria-hidden="true">!</span>
                <div>
                  <p className="result-title">Not yet. The scanners still report:</p>
                  <ul className="mt-2 list-disc pl-5 text-sm">
                    {result.remaining.map((r, i) => (
                      <li key={i}>
                        {r.label}
                        {r.line_number !== null ? ` on line ${r.line_number}` : ""}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}
          </>
        )}
      </section>
    </div>
  );
}

export default function PracticePage() {
  return (
    <main className="page-shell">
      <PracticeContent />
    </main>
  );
}
