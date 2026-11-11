export interface ActionState {
  ok?: boolean;
  error?: string;
  message?: string;
  /** Extra value shown once to the user (e.g. an invitation link). */
  reveal?: string;
}

export const initialActionState: ActionState = {};

// Errors raised deliberately by our RPCs and constraints carry
// human-readable messages; anything else is logged and hidden.
const USER_FACING_CODES = new Set(["22023", "23514", "42501", "54000", "28000"]);

export function describeDbError(error: { code?: string; message: string } | null): string {
  if (!error) return "Something went wrong. Please try again.";
  if (error.message.includes("row-level security")) return "You don't have permission to do that.";
  if (error.code && USER_FACING_CODES.has(error.code)) {
    return error.message.charAt(0).toUpperCase() + error.message.slice(1) + ".";
  }
  console.error("Unexpected database error", error);
  return "Something went wrong. Please try again.";
}
