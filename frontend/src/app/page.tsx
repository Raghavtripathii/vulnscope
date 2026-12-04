
import Link from "next/link";

const features = [
  { icon: "ϟ", title: "Fast Scanning", detail: "Analyze code in seconds" },
  { icon: "◇", title: "Accurate Detection", detail: "Multiple security checks" },
  { icon: "▥", title: "Detailed Reports", detail: "Understand every finding" },
  { icon: "▱", title: "Multiple Languages", detail: "Python and JavaScript" },
];

export default function HomePage() {
  return (
    <main className="landing-wrap">
      <section className="hero-card">
        <div className="hero-art" aria-hidden="true" />
        <div className="hero-shade" aria-hidden="true" />

        <header className="hero-nav">
          <Link href="/" className="brand">
            <span className="brand-mark">&lt;/&gt;</span>
            <span>VulnScope</span>
          </Link>

          <nav className="hero-links" aria-label="Main navigation">
            <Link className="active" href="/">Home</Link>
            <Link href="/scan">Scan</Link>
            <Link href="/dashboard">Dashboard</Link>
            <Link href="/practice">Practice</Link>
            <a href="#features">Features</a>
          </nav>

          <Link className="nav-cta" href="/login">
            Sign In <span>↗</span>
          </Link>
        </header>

        <div className="hero-content">
          <p className="eyebrow">
            <span /> CODE ANALYSIS&nbsp; · &nbsp;VULNERABILITY DETECTION&nbsp; · &nbsp;SECURITY REPORTS
          </p>

          <h1>
            See the risks.
            <br />
            <em>Secure the code.</em>
          </h1>

          <p className="hero-copy">
            Scan your code, uncover vulnerabilities, and build safer applications — one line at a time.
          </p>

          <div className="hero-actions">
            <Link href="/scan" className="primary-action">
              <span>▶</span> Scan Code
            </Link>

            <a
              href="https://github.com/Raghavtripathii/vulnscope"
              target="_blank"
              rel="noreferrer"
              className="secondary-action"
            >
              <span>⌘</span> Explore GitHub
            </a>
          </div>

          <div className="hero-note">
            <span className="pulse-dot" /> YOUR CODE&apos;S FIRST LINE OF DEFENCE
          </div>
        </div>

        <div className="feature-strip" id="features">
          {features.map((feature) => (
            <div className="feature" key={feature.title}>
              <span className="feature-icon">{feature.icon}</span>
              <span className="feature-copy">
                <strong>{feature.title}</strong>
                <small>{feature.detail}</small>
              </span>
            </div>
          ))}
        </div>

        <span className="corner-label">VULNSCOPE / 01</span>
      </section>

      <p className="landing-caption">
        A clearer view of what’s hiding in your code.
      </p>
    </main>
  );
}
