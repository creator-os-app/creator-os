import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { safeNextPath } from "@creator-os/domain";
import { getSession } from "@/lib/session";
import { signInWithGoogle } from "./actions";
import { MagicLinkForm } from "./magic-link-form";

export const metadata: Metadata = { title: "Sign in · Creator OS" };

const ERRORS: Record<string, string> = {
  callback: "That sign-in link is invalid or has expired. Request a new one.",
  google: "Google sign-in is unavailable right now. Use an email link instead.",
};

export default async function LoginPage({
  searchParams,
}: {
  searchParams: Promise<{ next?: string; error?: string }>;
}) {
  const { next: rawNext, error } = await searchParams;
  const next = safeNextPath(rawNext);
  if (await getSession()) redirect(next);

  return (
    <main className="narrow">
      <h1>Sign in to Creator OS</h1>
      <p className="muted">New here? The same link creates your account.</p>
      {error && ERRORS[error] ? (
        <p role="alert" className="error">
          {ERRORS[error]}
        </p>
      ) : null}
      <section className="card">
        <MagicLinkForm next={next} />
      </section>
      <section className="card">
        <form action={signInWithGoogle}>
          <input type="hidden" name="next" value={next} />
          <button type="submit" className="secondary">
            Continue with Google
          </button>
        </form>
      </section>
    </main>
  );
}
