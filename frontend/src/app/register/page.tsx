"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { post, ApiError } from "@/lib/api";
import type { RegisterPayload, User } from "@/types/auth";
import Navbar from "@/components/Navbar";
import PasswordInput from "@/components/PasswordInput";

export default function RegisterPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault(); setLoading(true); setError(null);
    try { const payload: RegisterPayload = { email, password }; await post<User>("/auth/register", payload); router.push("/"); }
    catch (err) { setError(err instanceof ApiError ? err.message : "Something went wrong"); }
    finally { setLoading(false); }
  }

  return (
    <main className="scenic-page auth-page">
      <section className="scenic-card auth-scene">
        <div className="scenic-art" aria-hidden="true" />
        <div className="scenic-overlay" aria-hidden="true" />
        <Navbar variant="scenic" />
        <div className="auth-content register-content">
          <div className="auth-intro">
            <p className="scene-kicker">START WITH A SAFER FOUNDATION</p>
            <h1>Make your<br /><em>code safer.</em></h1>
            <p>Create your workspace and turn security checks into a part of your workflow.</p>
            <div className="auth-benefits"><span>✦ Scan code for vulnerabilities</span><span>✦ Understand findings clearly</span><span>✦ Track your security progress</span></div>
          </div>
          <form onSubmit={handleSubmit} className="auth-form">
            <div className="auth-form-heading"><span className="form-mark">✦</span><div><h2>Create your account</h2><p>It only takes a minute to get started</p></div></div>
            <label htmlFor="email">Email address</label>
            <input id="email" type="email" placeholder="you@example.com" value={email} onChange={(e) => setEmail(e.target.value)} required />
            <label htmlFor="password">Create password</label>
            <PasswordInput id="password" value={password} onChange={setPassword} placeholder="At least 8 characters" minLength={8} autoComplete="new-password" />
            {error && <p className="auth-error">{error}</p>}
            <button type="submit" disabled={loading}>{loading ? "Creating account…" : "Create account"}<span>↗</span></button>
            <p className="auth-switch">Already have an account? <Link href="/login">Sign in</Link></p>
          </form>
        </div>
        <div className="scene-footer"><span>VULNSCOPE / JOIN THE COMMUNITY</span><span>SECURITY STARTS HERE</span></div>
      </section>
    </main>
  );
}
