"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { get, post } from "@/lib/api";
import { avatarLetter, firstNameFromEmail } from "@/lib/user";
import type { Me } from "@/types/auth";

type Variant = "plain" | "scenic";

/** Pages that draw their own illustrated card and place the navbar on top of the picture. */
export const SCENIC_ROUTES = ["/", "/scan", "/login", "/register"];

const LINKS: { href: string; label: string }[] = [
  { href: "/", label: "Home" },
  { href: "/scan", label: "Scan" },
  { href: "/dashboard", label: "Dashboard" },
  { href: "/practice", label: "Practice" },
];

function isActive(pathname: string, href: string): boolean {
  return href === "/" ? pathname === "/" : pathname === href || pathname.startsWith(`${href}/`);
}

export default function Navbar({ variant = "plain" }: { variant?: Variant }) {
  const pathname = usePathname();
  const router = useRouter();
  const [me, setMe] = useState<Me | null>(null);
  const [checked, setChecked] = useState(false);
  const [open, setOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    let active = true;
    async function check() {
      try {
        const currentUser = await get<Me>("/auth/me");
        if (active) setMe(currentUser);
      } catch {
        if (active) setMe(null);
      } finally {
        if (active) setChecked(true);
      }
    }
    check();
    return () => {
      active = false;
    };
  }, [pathname]);

  useEffect(() => {
    if (!open) return;
    function onDown(e: MouseEvent) {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) setOpen(false);
    }
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") setOpen(false);
    }
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  async function handleLogout() {
    setOpen(false);
    try {
      await post("/auth/logout", {});
    } finally {
      setMe(null);
      router.push("/login");
    }
  }

  const links = [...LINKS];
  if (me?.is_teacher) links.push({ href: "/teacher", label: "Teacher" });

  const name = firstNameFromEmail(me?.email);

  // The call-to-action never points at the page the visitor is already on.
  const cta =
    pathname === "/login"
      ? { href: "/register", label: "Create account" }
      : { href: "/login", label: "Sign in" };

  return (
    <header className={`nv nv--${variant}`}>
      <Link href="/" className="nv-brand" aria-label="VulnScope home">
        <span className="nv-mark" aria-hidden="true">&lt;/&gt;</span>
        VulnScope
      </Link>

      <nav className="nv-links" aria-label="Main navigation">
        {links.map((l) => (
          <Link
            key={l.href}
            href={l.href}
            className="nv-link"
            aria-current={isActive(pathname, l.href) ? "page" : undefined}
          >
            {l.label}
          </Link>
        ))}
      </nav>

      <div className="nv-right">
        {me ? (
          <div className="nv-user" ref={menuRef}>
            <button
              type="button"
              className="nv-user-btn"
              aria-haspopup="menu"
              aria-expanded={open}
              onClick={() => setOpen((v) => !v)}
            >
              <span className="nv-avatar" aria-hidden="true">{avatarLetter(me.email)}</span>
              <span className="nv-user-name">{name || "Account"}</span>
              <span className="nv-caret" aria-hidden="true">▾</span>
            </button>
            {open && (
              <div className="nv-menu" role="menu">
                <p className="nv-menu-email" title={me.email}>{me.email}</p>
                <button type="button" role="menuitem" className="nv-menu-item" onClick={handleLogout}>
                  Logout
                </button>
              </div>
            )}
          </div>
        ) : (
          checked && (
            <Link href={cta.href} className="nv-cta">
              {cta.label} <span aria-hidden="true">↗</span>
            </Link>
          )
        )}
      </div>
    </header>
  );
}

/** Mounted once in the root layout: shows the plain bar on every page that has no picture. */
export function AppNav() {
  const pathname = usePathname();
  if (SCENIC_ROUTES.includes(pathname)) return null;
  return <Navbar variant="plain" />;
}
