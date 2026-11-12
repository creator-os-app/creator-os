# Founder setup checklist

Everything here is done **by you, in your own accounts**. Nothing in this list
costs money. Never paste keys, passwords or tokens into chat, code or docs —
put them only where each step says.

Estimated time: about 45 minutes.

---

## 1. Your Windows machine (once)

Do day-to-day development inside **WSL2** (Linux on Windows); the Supabase
tools and file watching are far more reliable there.

1. PowerShell **as Administrator**: `wsl --install` → restart → finish the
   Ubuntu setup (username + password).
2. Install **Docker Desktop**, then Settings → Resources → WSL integration →
   enable for Ubuntu.
3. Install **VS Code** with the "WSL" extension. Open the repo with
   `code .` from the Ubuntu terminal.
4. In the Ubuntu terminal:

   ```bash
   curl -fsSL https://fnm.vercel.app/install | bash   # Node version manager
   source ~/.bashrc
   fnm install 24 && fnm use 24
   corepack enable                                   # provides pnpm
   git clone https://github.com/creator-os-app/creator-os.git
   cd creator-os && pnpm install
   pnpm db:start                                     # first run downloads images (~5 min)
   pnpm db:test                                      # should end with "Result: PASS"
   ```

If anything fails, paste the error output (not any keys) into chat.

## 2. Supabase project (your account, free tier)

1. Sign in at supabase.com with **your** account (GitHub sign-in is fine) and
   create an organisation called "Creator OS" on the **Free** plan.
2. New project → name `creator-os`, region closest to your users (e.g. US
   East), generate a strong database password and **store it in your password
   manager only**.
3. Apply the schema. **Easiest (browser only):** open
   `supabase/apply_all_migrations.sql` on GitHub (branch with the latest
   code), click the copy button, then Supabase dashboard → **SQL Editor →
   New query** → paste → **Run**. It runs as one transaction and refuses to
   run twice.

   Or, from your Ubuntu terminal in the repo folder:

   ```bash
   pnpm exec supabase login                     # opens a browser
   pnpm exec supabase link --project-ref <ref>  # <ref> is in the project URL; asks for the DB password
   pnpm exec supabase db push                   # applies the 6 migrations
   ```

4. Dashboard → **Authentication → URL Configuration**:
   - Site URL: `http://localhost:3000` (change when we deploy)
   - Redirect URLs: add `http://localhost:3000/auth/callback`
5. Dashboard → **Project Settings → API Keys**: copy the project URL and the
   **publishable** key (starts `sb_publishable_`; the legacy "anon" key also
   works) into `apps/web/.env.local`:

   ```
   NEXT_PUBLIC_SUPABASE_URL=https://<ref>.supabase.co
   NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_...
   NEXT_PUBLIC_SITE_URL=http://localhost:3000
   ```

   `.env.local` is git-ignored. **Do not copy the secret / service-role key
   anywhere** — Milestone 1 does not use it.

Free-tier notes: the project pauses after a week without activity (one click
to resume) and has no daily backups. We upgrade to Pro (~$25/mo) **before any
real user data**, with your approval. Supabase's built-in email sender is
heavily rate-limited — fine for the two of us, not for launch (custom SMTP is a
later task).

## 3. Sign in and make yourselves founders

1. `pnpm dev`, open http://localhost:3000, sign in with your email. You get a
   personal creator workspace automatically.
2. Your co-founder does the same (on their machine, or yours with their email).
3. Dashboard → **SQL Editor** → run, with both real emails:

   ```sql
   insert into public.staff_members (user_id, role)
   select id, 'founder' from auth.users
   where email in ('founder-one@example.com', 'founder-two@example.com')
   on conflict (user_id) do update set role = excluded.role, revoked_at = null;
   ```

   This is the **only** way to grant staff access (no app screen can do it).
   Reload the app: a "Command Center" link appears.

4. Optional: create a brand workspace (header → "New workspace"), invite your
   co-founder from **Members**, and accept the link while signed in as them.

## 4. Google sign-in (optional, 10 minutes)

1. console.cloud.google.com → create project "Creator OS" → **APIs & Services →
   OAuth consent screen**: External, app name "Creator OS", your support
   email; add yourselves as test users.
2. **Credentials → Create credentials → OAuth client ID** → Web application.
   Authorized redirect URI: the callback URL shown in Supabase under
   **Authentication → Sign In / Providers → Google** (looks like
   `https://<ref>.supabase.co/auth/v1/callback`).
3. Paste the client ID and client secret into that Supabase Google provider
   page and enable it. (They go in Supabase only — not in the repo.)

## 5. GitHub

1. Repo → **Settings → Branches → Add rule** for `main`: require a pull
   request and require the **CI** checks to pass.
2. Turn on **Settings → Code security → Secret scanning** (free for private
   repos on most plans; enable if offered).

## 6. Founding documents

The old README referred to `PRODUCT_REQUIREMENTS.md`,
`SECURITY_AND_OWNERSHIP.md`, `DATABASE_SCHEMA.md`, a `TASK_BOARD`, and
decisions D-012 to D-017. They are not in the repository, so the decisions
they record cannot be reviewed alongside the code.

1. Find them (they were on the earlier development VM or in the tool you used
   to write them). Export as Markdown or plain text if possible.
2. **Read each one for secrets first** — remove any keys, passwords, tokens,
   personal phone numbers or bank details.
3. Either:
   - **Easiest:** attach them in the chat with Claude and say "commit these to
     docs/founding". They will be reviewed, reconciled with the assessment,
     and committed; or
   - on github.com: open the repo, switch to the working branch, **Add file →
     Upload files**, type `docs/founding/` before the file names, commit.

Anything superseded by `docs/TECHNICAL_ASSESSMENT.md` will be marked as such
rather than deleted.

---

## What is still pending after this checklist

- Hosting choice (Cloudflare Workers via OpenNext vs Vercel Pro) — needs a
  hosting account in your name; a test deploy only with your approval.
- First CI run on GitHub (happens automatically on the first pull request).
