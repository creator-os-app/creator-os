import { describe, expect, it } from "vitest";
import { roleAtLeast, safeNextPath } from "./org";

describe("roleAtLeast", () => {
  it("orders roles like the database enum", () => {
    expect(roleAtLeast("owner", "admin")).toBe(true);
    expect(roleAtLeast("admin", "admin")).toBe(true);
    expect(roleAtLeast("member", "admin")).toBe(false);
    expect(roleAtLeast("viewer", "member")).toBe(false);
  });
});

describe("safeNextPath", () => {
  it("allows same-origin paths", () => {
    expect(safeNextPath("/app/profile")).toBe("/app/profile");
  });
  it.each([null, "", "https://evil.example", "//evil.example", "/\\evil.example", "app"])(
    "rejects %s",
    (next) => {
      expect(safeNextPath(next)).toBe("/app");
    },
  );
});
