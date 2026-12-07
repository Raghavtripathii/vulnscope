"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { post, ApiError } from "@/lib/api";
import type { LoginPayload, User } from "@/types/auth";
import Navbar from "@/components/Navbar";
import PasswordInput from "@/components/PasswordInput";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault(); setLoading(true); setError(null);
    try { const payload: LoginPayload = { email, password }; await post<User>("/auth/login", payload); router.push("/"); }
    catch (err) { setError(err instanceof ApiError ? err.message : "Something went wrong"); }
    finally { setLoading(false); }
  }

  return (
    <main className="scenic-page auth-page">
      <section className="scenic-card auth-scene">
        <div className="scenic-art" aria-hidden="true" />
        <div className="scenic-overlay" aria-hidden="true" />
        <Navbar variant="scenic" />
        <div className="auth-content">
          <div className="auth-intro">
            <p className="scene-kicker">YOUR CODE. YOUR SECURITY.</p>
            <h1>Welcome<br /><em>back.</em></h1>
            <p>Pick up where you left off. Your next secure release starts here.</p>
          </div>
          <form onSubmit={handleSubmit} className="auth-form">
            <div className="auth-form-heading"><span className="form-mark">&lt;/&gt;</span><div><h2>Sign in to VulnScope</h2><p>Access your scans and security insights</p></div></div>
            <label htmlFor="email">Email address</label>
            <input id="email" type="email" placeholder="you@example.com" value={email} onChange={(e) => setEmail(e.target.value)} required />
            <label htmlFor="password">Password</label>
            <PasswordInput id="password" value={password} onChange={setPassword} placeholder="Enter your password" autoComplete="current-password" />
            {error && <p className="auth-error">{error}</p>}
            <button type="submit" disabled={loading}>{loading ? "Signing in…" : "Sign in securely"}<span>↗</span></button>
            <p className="auth-switch">New to VulnScope? <Link href="/register">Create an account</Link></p>
          </form>
        </div>
        <div className="scene-footer"><span>VULNSCOPE / ACCESS PORTAL</span><span>BUILT FOR SAFER CODE</span></div>
      </section>
    </main>
  );
}
