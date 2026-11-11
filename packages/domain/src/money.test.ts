import { describe, expect, it } from "vitest";
import { formatMoney, parseMoneyInput, totalsByState } from "./money";

describe("formatMoney", () => {
  it("formats minor units", () => {
    expect(formatMoney(123456, "USD")).toBe("$1,234.56");
    expect(formatMoney(0, "USD")).toBe("$0.00");
  });
  it("respects zero-decimal currencies", () => {
    expect(formatMoney(5000, "JPY")).toBe("¥5,000");
  });
  it("rejects non-integers", () => {
    expect(() => formatMoney(1.5, "USD")).toThrow(RangeError);
  });
});

describe("parseMoneyInput", () => {
  it.each([
    ["80", 8000],
    ["$1,250.5", 125050],
    ["0.07", 7],
    [" 12.30 ", 1230],
  ])("parses %s", (input, expected) => {
    expect(parseMoneyInput(input, "USD")).toBe(expected);
  });
  it("avoids float rounding errors", () => {
    expect(parseMoneyInput("19.99", "USD")).toBe(1999);
    expect(parseMoneyInput("0.29", "USD")).toBe(29);
  });
  it.each(["", "abc", "-5", "1.234", "1.2.3", "1e5"])("rejects %s", (input) => {
    expect(parseMoneyInput(input, "USD")).toBeNull();
  });
  it("rejects decimals for zero-decimal currencies", () => {
    expect(parseMoneyInput("10.5", "JPY")).toBeNull();
    expect(parseMoneyInput("10", "JPY")).toBe(10);
  });
});

describe("totalsByState", () => {
  it("never blends states or currencies", () => {
    const totals = totalsByState([
      { state: "earned", currency: "USD", amount_cents: 1000 },
      { state: "earned", currency: "USD", amount_cents: 500 },
      { state: "earned", currency: "EUR", amount_cents: 700 },
      { state: "received", currency: "USD", amount_cents: 300 },
    ]);
    expect(totals.earned).toEqual({ USD: 1500, EUR: 700 });
    expect(totals.received).toEqual({ USD: 300 });
    expect(totals.potential).toEqual({});
  });
});
