/**
 * Creator OS — connector layer types (D-017).
 *
 * The core is platform-neutral. Every external platform (creator marketplaces
 * like TRYBE / Aspire / Join Brands / Insense / Collabstr, direct deals via
 * email, social platforms, payment processors) integrates through ONE
 * connector interface. Connectors translate between a platform's shape and
 * the core DTOs below; platform-specific payloads ride along in `raw` and are
 * stored in the core tables' jsonb `raw` column. Core code never sees a
 * platform-specific field.
 *
 * Honesty label: Designed + Implemented (types only). No connector performs
 * real network calls yet.
 */

export type PlatformSlug =
  | "trybe"
  | "aspire"
  | "joinbrands"
  | "insense"
  | "collabstr"
  | "direct"
  | "instagram"
  | "tiktok"
  | "manual"
  | (string & {}); // registry is data-driven (public.platforms); new slugs need no core change

/** What a connector can do. The core checks flags before offering an action. */
export interface ConnectorCapabilities {
  /** Link a creator's account on the platform (OAuth, API key, or manual). */
  connect: boolean;
  syncOpportunities: boolean;
  syncEarnings: boolean;
  /** Send a message through the platform. Core still requires human approval. */
  sendMessage: boolean;
}

/** Mirrors public.platform_connections for the connected creator account. */
export interface PlatformConnectionContext {
  connectionId: string;
  /** The creator organisation (public.organizations.id) that owns the connection. */
  orgId: string;
  platformSlug: PlatformSlug;
  externalAccountId?: string;
  externalHandle?: string;
  /**
   * Pointer to the credential in the vault/secret store. A connector resolves
   * it at call time; raw secrets never travel through core code or the DB.
   */
  credentialsRef?: string;
}

export interface ConnectResult {
  status: "connected" | "pending" | "error";
  externalAccountId?: string;
  externalHandle?: string;
  error?: string;
}

export interface SyncResult<T> {
  items: T[];
  /** ISO timestamp the connector assigns to this sync pass. */
  syncedAt: string;
  /** Opaque pagination/continuation cursor, if the platform supports one. */
  cursor?: string;
}

/**
 * Maps to public.opportunities (source = 'platform'). Stages are mapped onto
 * the core opportunity_stage enum by the connector. Anything
 * platform-specific goes in `raw`.
 */
export interface OpportunityDTO {
  externalId: string;
  brandName: string;
  title: string;
  brief?: string;
  url?: string;
  offeredCents?: number;
  currency?: string;
  stage:
    "lead" | "applied" | "negotiating" | "won" | "in_production" | "delivered" | "paid" | "lost";
  dueAt?: string;
  raw: Record<string, unknown>;
}

/** Maps to public.external_earnings. States are never pre-blended. */
export interface EarningDTO {
  /** externalId of the opportunity this earning belongs to, if known. */
  opportunityExternalId?: string;
  amountCents: number;
  currency: string;
  state: "potential" | "earned" | "receivable" | "received" | "disputed";
  brandName?: string;
  expectedPayDate?: string;
  receivedAt?: string;
}

export interface OutboundMessage {
  /** Platform-side thread/conversation reference, if replying. */
  externalThreadId?: string;
  counterpartyRef?: string;
  subject?: string;
  body: string;
}

export interface SendResult {
  externalId?: string;
  sentAt: string;
}

/**
 * The one interface every platform connector implements. Methods a platform
 * cannot support are excluded via `capabilities` and must throw
 * ConnectorNotSupportedError if called anyway.
 */
export interface PlatformConnector {
  readonly platformSlug: PlatformSlug;
  readonly capabilities: ConnectorCapabilities;

  connect(ctx: PlatformConnectionContext): Promise<ConnectResult>;
  syncOpportunities(ctx: PlatformConnectionContext): Promise<SyncResult<OpportunityDTO>>;
  syncEarnings(ctx: PlatformConnectionContext): Promise<SyncResult<EarningDTO>>;
  sendMessage(ctx: PlatformConnectionContext, message: OutboundMessage): Promise<SendResult>;
}

export class ConnectorNotImplementedError extends Error {
  constructor(platformSlug: string, method: string) {
    super(`Connector "${platformSlug}" does not implement ${method} yet`);
    this.name = "ConnectorNotImplementedError";
  }
}

export class ConnectorNotSupportedError extends Error {
  constructor(platformSlug: string, method: string) {
    super(`Connector "${platformSlug}" does not support ${method}`);
    this.name = "ConnectorNotSupportedError";
  }
}
