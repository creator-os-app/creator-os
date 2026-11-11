import Link from "next/link";
import { requireSession } from "@/lib/session";
import { switchOrg } from "./actions";

const KIND_LABEL = { creator: "Creator", brand: "Brand", agency: "Agency", internal: "Internal" };

export default async function AppLayout({ children }: { children: React.ReactNode }) {
  const { memberships, current, staffRole, profile } = await requireSession();

  return (
    <>
      <header className="site-header">
        <Link href="/app" className="brand">
          Creator OS
        </Link>
        <nav>
          <Link href="/app">Overview</Link>
          <Link href="/app/profile">Profile</Link>
          {!current.org.is_personal ? <Link href="/app/members">Members</Link> : null}
          {staffRole ? <Link href="/app/command-center">Command Center</Link> : null}
        </nav>
        <div className="header-tools">
          <form action={switchOrg} className="inline-form" aria-label="Switch workspace">
            <select name="orgId" defaultValue={current.org.id} aria-label="Workspace">
              {memberships.map((m) => (
                <option key={m.org.id} value={m.org.id}>
                  {m.org.is_personal ? "Personal" : m.org.name} · {KIND_LABEL[m.org.kind]}
                </option>
              ))}
            </select>
            <button type="submit" className="secondary">
              Switch
            </button>
          </form>
          <Link href="/app/organizations/new" className="muted">
            New workspace
          </Link>
          <form action="/auth/signout" method="post">
            <button type="submit" className="link" title={profile?.display_name ?? undefined}>
              Sign out
            </button>
          </form>
        </div>
      </header>
      <main>{children}</main>
    </>
  );
}
