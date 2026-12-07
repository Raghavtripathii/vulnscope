"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ApiError, get } from "@/lib/api";
import type { TeacherStats } from "@/types/learning";

type Problem = "login" | "forbidden" | string | null;

export default function TeacherPage() {
  const [stats, setStats] = useState<TeacherStats | null>(null);
  const [problem, setProblem] = useState<Problem>(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        setStats(await get<TeacherStats>("/teacher/stats"));
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) setProblem("login");
        else if (err instanceof ApiError && err.status === 403) setProblem("forbidden");
        else setProblem(err instanceof ApiError ? err.message : "Could not load class statistics");
      } finally {
        setLoaded(true);
      }
    }
    load();
  }, []);

  if (!loaded) return <main className="page-shell"><p className="muted">Loading class statistics…</p></main>;

  if (problem === "login") {
    return (
      <main className="page-shell"><div className="card">
        <h1 className="text-3xl font-black">Class overview</h1>
        <p className="muted mt-3">
          Please{" "}
          <Link href="/login" className="page-link">
            log in
          </Link>{" "}
          with a teacher account.
        </p>
      </div></main>
    );
  }

  if (problem === "forbidden") {
    return (
      <main className="page-shell"><div>
        <h1 className="mb-4 text-3xl font-black">Class overview</h1>
        <p className="notice notice-info">
          This page is for teacher accounts only.
        </p>
      </div></main>
    );
  }

  if (problem || !stats) {
    return (
      <main className="page-shell"><div>
        <h1 className="mb-4 text-3xl font-black">Class overview</h1>
        <p className="notice notice-error">
          {problem ?? "Could not load class statistics"}
        </p>
      </div></main>
    );
  }

  return (
    <main className="page-shell space-y-6">
      <div>
        <h1 className="text-4xl font-black tracking-tight">Class overview</h1>
        <p className="muted mt-2 text-sm">
          Totals across all students. Individual students are never shown.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="card">
          <p className="stat-label">Students</p>
          <p className="stat-value">{stats.students_count}</p>
        </div>
        <div className="card">
          <p className="stat-label">Scans</p>
          <p className="stat-value">{stats.scans_count}</p>
        </div>
        <div className="card">
          <p className="stat-label">Issues</p>
          <p className="stat-value">{stats.issues_total}</p>
        </div>
      </div>

      {stats.students_count < 5 && (
        <p className="notice notice-warn">
          With fewer than 5 students, these numbers can point to individuals. Treat them carefully.
        </p>
      )}

      <section className="card">
        <h2 className="section-title">Where the class struggles</h2>
        <p className="muted mt-1 text-sm">
          Sorted by how many students hit each problem. “Repeating” means the student hit it in two or
          more separate scans.
        </p>
        <div className="mt-4 overflow-x-auto">
          <table className="dash-table">
            <thead>
              <tr>
                <th>Problem type</th>
                <th>Students affected</th>
                <th>Share of class</th>
                <th>Repeating</th>
                <th>Issues</th>
              </tr>
            </thead>
            <tbody>
              {stats.classes.map((c) => (
                <tr key={c.vulnerability_class}>
                  <td className="font-bold">{c.label}</td>
                  <td>{c.students_affected}</td>
                  <td>
                    <div className="flex items-center gap-2">
                      <div className="bar w-24">
                        <span
                          style={{ width: `${Math.round(c.share_of_students * 100)}%` }}
                        />
                      </div>
                      <span>{Math.round(c.share_of_students * 100)}%</span>
                    </div>
                  </td>
                  <td>{c.students_repeating}</td>
                  <td>{c.issues_total}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}
