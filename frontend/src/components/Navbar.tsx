
"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { get, post } from "@/lib/api";
import type { Me } from "@/types/auth";

export default function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const [me, setMe] = useState<Me | null>(null);
  const [checked, setChecked] = useState(false);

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

  async function handleLogout() {
    try {
      await post("/auth/logout", {});
    } finally {
      setMe(null);
      router.push("/login");
    }
  }

  return (
    <nav className="app-nav" aria-label="Main navigation">
      <Link href="/" className="app-brand" aria-label="VulnScope scan page">
        <span className="app-brand-mark" aria-hidden="true">&lt;/&gt;</span>
        VulnScope
      </Link>

      <div className="app-nav-links">
        <Link href="/" className={pathname === "/" ? "selected" : ""}>
          Scan
        </Link>

        {me && (
          <>
            <Link
              href="/practice"
              className={pathname.startsWith("/practice") ? "selected" : ""}
            >
              Practice
            </Link>
            <Link
              href="/dashboard"
              className={pathname.startsWith("/dashboard") ? "selected" : ""}
            >
              Dashboard
            </Link>
            {me.is_teacher && (
              <Link
                href="/teacher"
                className={pathname.startsWith("/teacher") ? "selected" : ""}
              >
                Teacher
              </Link>
            )}
            <span className="nav-email" title="Signed in as">
              {me.email}
            </span>
            <button type="button" onClick={handleLogout} className="nav-login">
              Logout
            </button>
          </>
        )}

        {checked && !me && (
          <>
            <Link href="/login" className={pathname === "/login" ? "selected" : ""}>
              Login
            </Link>
            <Link href="/register" className="nav-register">
              Register
            </Link>
          </>
        )}
      </div>
    </nav>
  );
}
