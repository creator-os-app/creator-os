import Link from "next/link";

export default function HomePage() {
  return (
    <>
      <header className="site-header">
        <Link href="/" className="brand">
          Creator OS
        </Link>
        <nav>
          <Link href="/login">Sign in</Link>
        </nav>
      </header>
      <main>
        <h1>
          Creator OS <span className="label">Early development</span>
        </h1>
        <p>
          One pipeline for a UGC creator&apos;s work across every platform and direct brand deal —
          with money tracked by stage (potential, earned, invoiced, received), never blended.
        </p>
        <p className="muted">
          Milestone 1 (secure foundation) is in progress: accounts, workspaces and team access work;
          the deal pipeline, AI scripting and video tools are not built yet.
        </p>
        <p>
          <Link href="/login" className="button">
            Sign in or create an account
          </Link>
        </p>
      </main>
    </>
  );
}
