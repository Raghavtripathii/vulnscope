import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { describe, expect, it } from "vitest";
import PasswordInput from "@/components/PasswordInput";

function Harness() {
  const [value, setValue] = useState("");
  return (
    <>
      <label htmlFor="pw">Password</label>
      <PasswordInput id="pw" value={value} onChange={setValue} />
    </>
  );
}

describe("PasswordInput", () => {
  it("hides the password by default and reveals it when the eye is pressed", async () => {
    render(<Harness />);
    const input = screen.getByLabelText("Password");
    await userEvent.type(input, "hunter2hunter2");
    expect(input).toHaveAttribute("type", "password");

    await userEvent.click(screen.getByRole("button", { name: "Show password" }));
    expect(input).toHaveAttribute("type", "text");
    expect(input).toHaveValue("hunter2hunter2");

    await userEvent.click(screen.getByRole("button", { name: "Hide password" }));
    expect(input).toHaveAttribute("type", "password");
  });

  it("does not submit the form when the eye is pressed", async () => {
    let submitted = false;
    render(
      <form onSubmit={(e) => { e.preventDefault(); submitted = true; }}>
        <PasswordInput id="pw" value="x" onChange={() => {}} />
      </form>,
    );
    await userEvent.click(screen.getByRole("button", { name: "Show password" }));
    expect(submitted).toBe(false);
  });
});
