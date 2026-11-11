import { ActionForm } from "@/components/action-form";
import { requireSession } from "@/lib/session";
import { createOrganization } from "../../actions";

export default async function NewOrganizationPage() {
  await requireSession("/app/organizations/new");
  return (
    <>
      <h1>New workspace</h1>
      <p className="muted">
        You already have a personal creator workspace. Create another one for a brand you run, an
        agency, or a creator you manage. You will be its owner and can invite your team.
      </p>
      <section className="card">
        <ActionForm
          action={createOrganization}
          submitLabel="Create workspace"
          pendingLabel="Creating…"
        >
          <label>
            Type
            <select name="kind" defaultValue="brand">
              <option value="brand">Brand</option>
              <option value="agency">Agency</option>
              <option value="creator">Creator (managed)</option>
            </select>
          </label>
          <label>
            Name
            <input name="name" maxLength={120} required />
          </label>
        </ActionForm>
      </section>
    </>
  );
}
