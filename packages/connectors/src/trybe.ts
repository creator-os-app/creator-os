/**
 * TRYBE connector — connector #1 (D-017), STUB.
 *
 * Implements the PlatformConnector shape only. No real API calls, no
 * credentials, no scraping. TRYBE has no public creator API as of Nov 2026;
 * the real sync path is a founder decision (official API if one appears, or
 * an approved export/import flow). Until then every method throws
 * ConnectorNotImplementedError so callers fail loudly instead of silently
 * syncing nothing.
 *
 * Honesty label: Implemented (interface shape only).
 */
import {
  ConnectorNotImplementedError,
  type ConnectResult,
  type ConnectorCapabilities,
  type EarningDTO,
  type OutboundMessage,
  type PlatformConnectionContext,
  type PlatformConnector,
  type OpportunityDTO,
  type SendResult,
  type SyncResult,
} from "./types";

export class TrybeConnector implements PlatformConnector {
  readonly platformSlug = "trybe" as const;

  readonly capabilities: ConnectorCapabilities = {
    connect: true,
    syncOpportunities: true,
    syncEarnings: true,
    sendMessage: true,
  };

  async connect(_ctx: PlatformConnectionContext): Promise<ConnectResult> {
    // TODO(connector-trybe): decide the link mechanism once TRYBE exposes an
    // official one. Until then a connection row is created manually in the
    // product (status "pending") and this stub must not pretend otherwise.
    throw new ConnectorNotImplementedError(this.platformSlug, "connect");
  }

  async syncOpportunities(_ctx: PlatformConnectionContext): Promise<SyncResult<OpportunityDTO>> {
    // TODO(connector-trybe): map TRYBE programs/submissions onto
    // OpportunityDTO stages; platform payload into `raw`. Requires an
    // official API or an approved export format — no scraping.
    throw new ConnectorNotImplementedError(this.platformSlug, "syncOpportunities");
  }

  async syncEarnings(_ctx: PlatformConnectionContext): Promise<SyncResult<EarningDTO>> {
    // TODO(connector-trybe): map TRYBE earnings onto external_earnings states
    // without blending them; expected pay dates stay explicit per row.
    throw new ConnectorNotImplementedError(this.platformSlug, "syncEarnings");
  }

  async sendMessage(
    _ctx: PlatformConnectionContext,
    _message: OutboundMessage,
  ): Promise<SendResult> {
    // Core rule: outbound messages are drafted by agents and sent only after
    // explicit human approval (messages table arrives in a later milestone).
    throw new ConnectorNotImplementedError(this.platformSlug, "sendMessage");
  }
}
