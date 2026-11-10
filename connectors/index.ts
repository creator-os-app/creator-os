/**
 * Connector registry (D-017). The registry mirrors the public.platforms
 * table: adding a platform means adding a connector here and a row there —
 * the core never changes.
 *
 * Registered: trybe (stub).
 * Backlog (TASK_BOARD T-020): aspire, joinbrands, insense, collabstr,
 * direct (Gmail/email deals), instagram, tiktok, stripe, manual.
 */
import type { PlatformConnector, PlatformSlug } from "./types";
import { TrybeConnector } from "./trybe";

const registry = new Map<PlatformSlug, () => PlatformConnector>([
  ["trybe", () => new TrybeConnector()],
]);

export function getConnector(slug: PlatformSlug): PlatformConnector {
  const factory = registry.get(slug);
  if (!factory) {
    throw new Error(`No connector registered for platform "${slug}"`);
  }
  return factory();
}

export function registeredPlatforms(): PlatformSlug[] {
  return [...registry.keys()];
}

export * from "./types";
export { TrybeConnector } from "./trybe";
