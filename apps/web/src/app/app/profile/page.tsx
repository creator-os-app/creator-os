import { ActionForm } from "@/components/action-form";
import { requireSession } from "@/lib/session";
import { updateAccount, updateBrandProfile, updateCreatorProfile } from "../actions";

const TIME_ZONES = Intl.supportedValuesOf("timeZone");

export default async function ProfilePage() {
  const { supabase, current, profile } = await requireSession("/app/profile");
  const org = current.org;
  const canEdit = current.role !== "viewer";

  const [creator, brand] = await Promise.all([
    org.kind === "creator"
      ? supabase
          .from("creator_profiles")
          .select("headline, bio, niches, languages, country")
          .eq("org_id", org.id)
          .maybeSingle()
      : null,
    org.kind === "brand"
      ? supabase
          .from("brand_profiles")
          .select("website, industry, description")
          .eq("org_id", org.id)
          .maybeSingle()
      : null,
  ]);

  return (
    <>
      <h1>Profile</h1>

      <section className="card">
        <h2>Your account</h2>
        <ActionForm action={updateAccount} submitLabel="Save account">
          <label>
            Display name
            <input
              name="display_name"
              defaultValue={profile?.display_name ?? ""}
              maxLength={80}
              required
            />
          </label>
          <label>
            Time zone{" "}
            <span className="muted small">(used for deadlines and your morning brief)</span>
            <select name="timezone" defaultValue={profile?.timezone ?? "UTC"}>
              {["UTC", ...TIME_ZONES.filter((tz) => tz !== "UTC")].map((tz) => (
                <option key={tz} value={tz}>
                  {tz}
                </option>
              ))}
            </select>
          </label>
        </ActionForm>
      </section>

      {creator?.data ? (
        <section className="card">
          <h2>Creator profile</h2>
          {!canEdit ? <p className="muted">You have view-only access to this workspace.</p> : null}
          <ActionForm action={updateCreatorProfile} submitLabel="Save creator profile">
            <fieldset disabled={!canEdit}>
              <label>
                Headline
                <input
                  name="headline"
                  defaultValue={creator.data.headline ?? ""}
                  maxLength={140}
                  placeholder="Skincare & wellness UGC creator — 120+ videos delivered"
                />
              </label>
              <label>
                Bio
                <textarea
                  name="bio"
                  defaultValue={creator.data.bio ?? ""}
                  maxLength={2000}
                  rows={4}
                />
              </label>
              <label>
                Niches <span className="muted small">(comma-separated)</span>
                <input
                  name="niches"
                  defaultValue={creator.data.niches.join(", ")}
                  placeholder="skincare, fitness, home"
                />
              </label>
              <label>
                Languages <span className="muted small">(comma-separated)</span>
                <input
                  name="languages"
                  defaultValue={creator.data.languages.join(", ")}
                  placeholder="English, Spanish"
                />
              </label>
              <label>
                Country <span className="muted small">(two-letter code)</span>
                <input
                  name="country"
                  defaultValue={creator.data.country ?? ""}
                  maxLength={2}
                  placeholder="US"
                />
              </label>
            </fieldset>
          </ActionForm>
        </section>
      ) : null}

      {brand?.data ? (
        <section className="card">
          <h2>Brand profile</h2>
          {!canEdit ? <p className="muted">You have view-only access to this workspace.</p> : null}
          <ActionForm action={updateBrandProfile} submitLabel="Save brand profile">
            <fieldset disabled={!canEdit}>
              <label>
                Website
                <input
                  name="website"
                  type="url"
                  defaultValue={brand.data.website ?? ""}
                  placeholder="https://"
                />
              </label>
              <label>
                Industry
                <input name="industry" defaultValue={brand.data.industry ?? ""} maxLength={80} />
              </label>
              <label>
                Description
                <textarea
                  name="description"
                  defaultValue={brand.data.description ?? ""}
                  maxLength={2000}
                  rows={4}
                />
              </label>
            </fieldset>
          </ActionForm>
        </section>
      ) : null}
    </>
  );
}
