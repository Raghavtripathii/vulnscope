import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import Navbar, { AppNav } from "@/components/Navbar";

const get = vi.fn();
const post = vi.fn();
const push = vi.fn();
let pathname = "/";

vi.mock("@/lib/api", async (importOriginal) => {
  const original = await importOriginal<typeof import("@/lib/api")>();
  return {
    ...original,
    get: (...args: unknown[]) => get(...args),
    post: (...args: unknown[]) => post(...args),
  };
});

vi.mock("next/navigation", () => ({
  usePathname: () => pathname,
  useRouter: () => ({ push }),
}));

describe("Navbar", () => {
  beforeEach(() => {
    get.mockReset();
    post.mockReset();
    push.mockReset();
    pathname = "/";
  });

  it("shows the same four links and a Sign in button to someone who is not signed in", async () => {
    const { ApiError } = await import("@/lib/api");
    get.mockRejectedValue(new ApiError(401, "login required"));
    render(<Navbar />);
    expect(await screen.findByRole("link", { name: /Sign in/ })).toHaveAttribute("href", "/login");
    for (const label of ["Home", "Scan", "Dashboard", "Practice"]) {
      expect(screen.getByRole("link", { name: label })).toBeInTheDocument();
    }
    expect(screen.queryByText("Login")).not.toBeInTheDocument();
    expect(screen.queryByText("Teacher")).not.toBeInTheDocument();
  });

  it("does not offer a link to the page the visitor is already on", async () => {
    pathname = "/login";
    const { ApiError } = await import("@/lib/api");
    get.mockRejectedValue(new ApiError(401, "login required"));
    render(<Navbar />);
    expect(await screen.findByRole("link", { name: /Create account/ })).toHaveAttribute("href", "/register");
    expect(screen.queryByRole("link", { name: /Sign in/ })).not.toBeInTheDocument();
  });

  it("marks the current page", async () => {
    pathname = "/practice";
    const { ApiError } = await import("@/lib/api");
    get.mockRejectedValue(new ApiError(401, "login required"));
    render(<Navbar />);
    expect(screen.getByRole("link", { name: "Practice" })).toHaveAttribute("aria-current", "page");
    expect(screen.getByRole("link", { name: "Home" })).not.toHaveAttribute("aria-current");
  });

  it("shows an avatar and first name, and keeps the full e-mail inside the dropdown", async () => {
    get.mockResolvedValue({ id: 1, email: "viahal.24scse1010614@example.com", is_teacher: false });
    render(<Navbar />);
    const button = await screen.findByRole("button", { name: /Viahal/ });
    expect(button).toHaveTextContent("V");
    expect(screen.queryByText("viahal.24scse1010614@example.com")).not.toBeInTheDocument();
    await userEvent.click(button);
    expect(screen.getByText("viahal.24scse1010614@example.com")).toBeInTheDocument();
    expect(screen.queryByText("Teacher")).not.toBeInTheDocument();
  });

  it("shows the Teacher link only for teachers", async () => {
    get.mockResolvedValue({ id: 2, email: "teacher@example.com", is_teacher: true });
    render(<Navbar />);
    expect(await screen.findByRole("link", { name: "Teacher" })).toBeInTheDocument();
  });

  it("logs out from the dropdown and goes to the login page", async () => {
    get.mockResolvedValue({ id: 1, email: "student@example.com", is_teacher: false });
    post.mockResolvedValue(undefined);
    render(<Navbar />);
    await userEvent.click(await screen.findByRole("button", { name: /Student/ }));
    await userEvent.click(screen.getByRole("menuitem", { name: "Logout" }));
    expect(post).toHaveBeenCalledWith("/auth/logout", {});
    expect(push).toHaveBeenCalledWith("/login");
  });

  it("is not added a second time on pages that draw their own navbar over the picture", () => {
    pathname = "/scan";
    get.mockResolvedValue({ id: 1, email: "a@b.co", is_teacher: false });
    const { container } = render(<AppNav />);
    expect(container).toBeEmptyDOMElement();
  });
});
