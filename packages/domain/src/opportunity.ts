export const OPPORTUNITY_STAGES = [
  "lead",
  "applied",
  "negotiating",
  "won",
  "in_production",
  "delivered",
  "paid",
  "lost",
] as const;
export type OpportunityStage = (typeof OPPORTUNITY_STAGES)[number];

export const OPPORTUNITY_STAGE_LABELS: Record<OpportunityStage, string> = {
  lead: "Lead",
  applied: "Applied",
  negotiating: "Negotiating",
  won: "Won",
  in_production: "In production",
  delivered: "Delivered",
  paid: "Paid",
  lost: "Lost",
};

/** Stages where the creator still has work or follow-up to do. */
export function isActiveStage(stage: OpportunityStage): boolean {
  return stage !== "paid" && stage !== "lost";
}
