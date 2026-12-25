import { expect, it, vi } from "vitest";
import { watchDesk } from "./realtime";
import type { SupabaseClient } from "@supabase/supabase-js";

function fixture() {
  let signal: () => void = () => {},
    state: (s: string) => void = () => {};
  const channel = {
    on: vi.fn((_: string, _filter: unknown, fn: () => void) => {
      signal = fn;
      return channel;
    }),
    subscribe: (fn: typeof state) => {
      state = fn;
      return channel;
    },
  };
  const client = {
    auth: {
      getSession: async () => ({
        data: { session: { access_token: "staff" } },
      }),
    },
    realtime: { setAuth: vi.fn() },
    channel: vi.fn(() => channel),
    removeChannel: vi.fn(),
  };
  return {
    client: client as unknown as SupabaseClient,
    channel,
    signal: () => signal(),
    state: (s: string) => state(s),
  };
}
it("ignores judge tokens", async () => {
  const f = fixture();
  const stop = watchDesk(f.client, "pilot", "judge", vi.fn(), vi.fn());
  await Promise.resolve();
  expect(f.client.channel).not.toHaveBeenCalled();
  stop();
});
it("coalesces notifications, catches up on reconnect, and stops on logout", async () => {
  vi.useFakeTimers();
  try {
    const f = fixture(),
      status = vi.fn(),
      reload = vi.fn();
    const stop = watchDesk(f.client, "pilot", "staff", status, reload);
    await vi.advanceTimersByTimeAsync(0);
    expect(f.channel.on).toHaveBeenCalledWith(
      "postgres_changes",
      expect.objectContaining({
        table: "rescue_signals",
        filter: "tenant=eq.pilot",
      }),
      expect.any(Function),
    );
    f.state("SUBSCRIBED");
    f.signal();
    f.signal();
    vi.advanceTimersByTime(500);
    expect(reload).toHaveBeenCalledTimes(1);
    f.state("CHANNEL_ERROR");
    expect(status).toHaveBeenLastCalledWith("Polling fallback");
    f.state("SUBSCRIBED");
    vi.advanceTimersByTime(500);
    f.signal();
    stop();
    vi.advanceTimersByTime(500);
    expect(reload).toHaveBeenCalledTimes(2);
    expect(f.client.removeChannel).toHaveBeenCalledOnce();
  } finally {
    vi.useRealTimers();
  }
});
