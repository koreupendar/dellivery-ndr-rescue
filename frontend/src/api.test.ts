import { it, expect } from "vitest";
import { dateKey, getStats, Row, group } from "./api";
it("groups by the date in India", () =>
  expect(dateKey(Date.parse("2026-12-23T19:00:00Z"))).toBe("2026-12-24"));
it("separates a verified return from a recovery and a pending payment", () => {
  const rows = [
    { resolved: 160, failed: 100, state: "resolved", outcome: "rto" },
    { state: "payment_pending", outcome: "payment-mode" },
    { resolved: 280, failed: 100, state: "resolved", outcome: "address" },
    { state: "human" },
  ] as Row[];
  expect(getStats(rows)).toEqual({
    total: 4,
    open: 1,
    needs: 1,
    resolved: 2,
    actions: 1,
    median: 2,
  });
  expect(getStats([]).median).toBe(null);
});
it("groups observations by frequency", () =>
  expect(group(["a", "b", "b"])).toEqual([
    ["b", 2],
    ["a", 1],
  ]));
