import Link from "next/link";

export default function ScenicHeader({ active }: { active: "scan" | "login" | "register" }) {
  return (
    <header className="scenic-header">
      <Link href="/" className="scenic-brand"><span className="scenic-brand-mark">&lt;/&gt;</span>VulnScope</Link>
      <nav className="scenic-nav" aria-label="Main navigation">
        <Link href="/" >Home</Link>
        <Link href="/scan" className={active === "scan" ? "is-active" : ""}>Scan</Link>
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/practice">Practice</Link>
        <Link href="/login" className={active === "login" ? "is-active" : ""}>Login</Link>
      </nav>
      <Link href={active === "register" ? "/login" : "/register"} className="scenic-header-cta">
        {active === "register" ? "Sign in" : "Get started"} <span>↗</span>
      </Link>
    </header>
  );
}
