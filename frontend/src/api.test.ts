import { it, expect } from "vitest";
import {
  dateKey,
  getStats,
  Row,
  group,
  shipmentStats,
  costPerRescue,
  freeTierEstimate,
  replaySample,
} from "./api";
it("counts each brand shipment once and uses the latest failure for the proxy", () => {
  const rows = [
    {
      brand_id: "a",
      awb: "1",
      failed: 20,
      state: "resolved",
      outcome: "rto",
      responded: true,
    },
    {
      brand_id: "a",
      awb: "1",
      failed: 10,
      state: "resolved",
      outcome: "reattempt",
      responded: true,
    },
    {
      brand_id: "b",
      awb: "1",
      failed: 10,
      state: "resolved",
      outcome: "address",
      responded: true,
    },
    {
      brand_id: "b",
      awb: "2",
      failed: 10,
      state: "payment_pending",
      outcome: "payment-mode",
    },
    {
      brand_id: "b",
      awb: "3",
      failed: 10,
      state: "waiting",
      outcome: "address",
    },
  ] as Row[];
  expect(shipmentStats(rows)).toEqual({
    total: 4,
    contacted: 2,
    rescued: 1,
    rate: 25,
  });
  expect(shipmentStats([]).rate).toBeNull();
  expect(costPerRescue("35", "2", 4)).toBe(17.5);
  for (const [cost, n] of [
    ["", "1"],
    ["12", "0"],
    ["0", "5"],
    ["-1", "2"],
    ["1", "1.5"],
  ])
    expect(costPerRescue(cost, n, 4)).toBeNull();
});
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

it("does not report zero cost for an empty queue", () => {
  expect(freeTierEstimate(0)).toBeNull();
  expect(freeTierEstimate(1)).toBe(0);
  expect(freeTierEstimate(replaySample.reattempt + replaySample.address)).toBe(
    0,
  );
});
