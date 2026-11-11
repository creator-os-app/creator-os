"use client";

import { startTransition, useActionState, type FormEvent, type ReactNode } from "react";
import { initialActionState, type ActionState } from "@/lib/action-state";

/** A form bound to a server action, with pending state and inline feedback. */
export function ActionForm({
  action,
  children,
  submitLabel,
  pendingLabel = "Saving…",
  className,
  inline = false,
}: {
  action: (state: ActionState, formData: FormData) => Promise<ActionState>;
  children?: ReactNode;
  submitLabel: string;
  pendingLabel?: string;
  className?: string;
  inline?: boolean;
}) {
  const [state, formAction, pending] = useActionState(action, initialActionState);
  // Submitting through onSubmit (instead of only the `action` prop) stops
  // React from resetting the form, so a validation error never discards
  // what the user typed. `action` still works when JavaScript is off.
  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    startTransition(() => formAction(data));
  }
  return (
    <form
      action={formAction}
      onSubmit={onSubmit}
      className={className ?? (inline ? "inline-form" : "stack")}
    >
      {children}
      <button type="submit" disabled={pending}>
        {pending ? pendingLabel : submitLabel}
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
      {state.reveal ? (
        <p className="reveal">
          <code>{state.reveal}</code>
        </p>
      ) : null}
    </form>
  );
}
