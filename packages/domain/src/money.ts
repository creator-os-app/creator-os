/**
 * Money rules (see docs/TECHNICAL_ASSESSMENT.md):
 * - Amounts are integers in the currency's minor unit ("cents"), never floats.
 * - Totals are grouped by state AND currency; nothing here ever blends
 *   potential/earned/received money or different currencies into one number.
 */

export const EARNING_STATES = [
  "potential",
  "earned",
  "receivable",
  "received",
  "disputed",
] as const;
export type EarningState = (typeof EARNING_STATES)[number];

export const EARNING_STATE_LABELS: Record<EarningState, string> = {
  potential: "Potential",
  earned: "Earned (approved)",
  receivable: "Invoiced / owed",
  received: "Received",
  disputed: "Disputed",
};

function minorDigits(currency: string): number {
  return (
    new Intl.NumberFormat("en-US", { style: "currency", currency }).resolvedOptions()
      .maximumFractionDigits ?? 2
  );
}

/** Format integer minor units for display, e.g. 123456 USD → "$1,234.56". */
export function formatMoney(minor: number, currency: string, locale = "en-US"): string {
  if (!Number.isSafeInteger(minor)) {
    throw new RangeError(`Money amounts must be safe integers, got ${minor}`);
  }
  const digits = minorDigits(currency);
  return new Intl.NumberFormat(locale, {
    style: "currency",
    currency,
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(minor / 10 ** digits);
}

/**
 * Parse user input like "1,250.5" or "$80" into integer minor units without
 * floating-point arithmetic. Returns null for anything that is not a plain,
 * non-negative amount with at most the currency's number of decimals.
 */
export function parseMoneyInput(input: string, currency: string): number | null {
  const cleaned = input
    .trim()
    .replace(/^[^\d.-]+/, "")
    .replace(/,/g, "");
  const digits = minorDigits(currency);
  const match = /^(\d+)(?:\.(\d*))?$/.exec(cleaned);
  if (!match) return null;
  const whole = match[1] ?? "0";
  const frac = match[2] ?? "";
  if (frac.length > digits) return null;
  const minor = Number(whole + frac.padEnd(digits, "0"));
  return Number.isSafeInteger(minor) ? minor : null;
}

export interface MoneyRow {
  state: EarningState;
  currency: string;
  amount_cents: number;
}

/** Sum rows into state → currency → minor units. Never blends either axis. */
export function totalsByState(
  rows: readonly MoneyRow[],
): Record<EarningState, Record<string, number>> {
  const totals = Object.fromEntries(EARNING_STATES.map((s) => [s, {}])) as Record<
    EarningState,
    Record<string, number>
  >;
  for (const row of rows) {
    const bucket = totals[row.state];
    const next = (bucket[row.currency] ?? 0) + row.amount_cents;
    if (!Number.isSafeInteger(next)) throw new RangeError("Money total overflow");
    bucket[row.currency] = next;
  }
  return totals;
}
