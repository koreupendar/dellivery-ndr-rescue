import { it, expect, vi } from "vitest";
import { loadDesk } from "./api";
it("restarts if cases change during paging and keeps all scoped results for metrics", async () => {
  const read = vi.fn();
  for (const [revision, id, next_offset] of [
    ["a", "one", 1],
    ["b", "one", null],
    ["b", "two", 1],
    ["b", "one", null],
  ])
    read.mockResolvedValueOnce({ revision, rows: [{ id }], next_offset });
  const result = await loadDesk("token", undefined, read);
  expect(result.rows.map((r) => r.id)).toEqual(["two", "one"]);
  expect(read.mock.calls[1][0]).toContain("offset=1");
  read.mockResolvedValueOnce({
    revision: "b",
    rows: [],
    unchanged: true,
    usage: [1],
  });
  const refreshed = await loadDesk("token", result, read);
  expect(refreshed.rows).toBe(result.rows);
  expect(refreshed.usage).toEqual([1]);
});
it("refuses a looping page", async () => {
  const read = vi
    .fn()
    .mockResolvedValue({
      revision: "a",
      rows: [{ id: "one" }],
      next_offset: 1,
    });
  await expect(loadDesk("token", undefined, read)).rejects.toThrow(
    "Invalid desk page",
  );
});
