/** The database stores only an e-mail address, so a display name is derived from it. */
export function firstNameFromEmail(email: string | null | undefined): string {
  if (!email) return "";
  const local = email.split("@")[0] ?? "";
  const letters = local.match(/^[A-Za-z]+/)?.[0] ?? "";
  if (letters.length < 2) return "";
  return letters.charAt(0).toUpperCase() + letters.slice(1).toLowerCase();
}

export function avatarLetter(email: string | null | undefined): string {
  const name = firstNameFromEmail(email);
  if (name) return name.charAt(0);
  return (email?.trim().charAt(0) || "?").toUpperCase();
}
