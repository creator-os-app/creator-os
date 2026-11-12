"use client";

import { startTransition, useActionState, type FormEvent } from "react";
import { initialActionState } from "@/lib/action-state";
import { sendMagicLink } from "./actions";

export function MagicLinkForm({ next }: { next: string }) {
  const [state, action, pending] = useActionState(sendMagicLink, initialActionState);
  // onSubmit keeps the typed email on error (React resets forms submitted via `action`).
  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    startTransition(() => action(data));
  }
  return (
    <form action={action} onSubmit={onSubmit} className="stack">
      <input type="hidden" name="next" value={next} />
      <label>
        Email
        <input type="email" name="email" autoComplete="email" required />
      </label>
      <button type="submit" disabled={pending}>
        {pending ? "Sending…" : "Email me a sign-in link"}
      </button>
      {state.error ? (
        <p role="alert" className="error">
          {state.error}
        </p>
      ) : null}
      {state.message ? (
        <p role="status" className="success">
          {state.message}
        </p>
      ) : null}
    </form>
  );
}
