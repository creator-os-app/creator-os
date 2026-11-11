import Link from "next/link";
import { ActionForm } from "@/components/action-form";
import { requireSession } from "@/lib/session";
import { acceptInvitation } from "../../app/actions";

export default async function InvitePage({ params }: { params: Promise<{ token: string }> }) {
  const { token } = await params;
  const { user } = await requireSession(`/invite/${token}`);

  return (
    <main className="narrow">
      <h1>You&apos;ve been invited</h1>
      <p>
        Someone invited <strong>{user.email}</strong> to join their workspace on Creator OS.
      </p>
      <section className="card">
        <ActionForm
          action={acceptInvitation}
          submitLabel="Accept invitation"
          pendingLabel="Joining…"
        >
          <input type="hidden" name="token" value={token} />
        </ActionForm>
      </section>
      <p className="muted small">
        Signed in with the wrong account? The invitation only works for the address it was sent to.{" "}
        <Link href="/app">Go to your workspace</Link>
      </p>
    </main>
  );
}
