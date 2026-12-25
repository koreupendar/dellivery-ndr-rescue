import type { SupabaseClient, RealtimeChannel } from "@supabase/supabase-js";

// Signals only invalidate the view. The API still authorizes every record read.
export function watchDesk(
  client: SupabaseClient,
  tenant: string,
  token: string,
  status: (label: string) => void,
  refresh: () => void,
) {
  let stopped = false,
    channel: RealtimeChannel | undefined;
  let pending: ReturnType<typeof setTimeout> | undefined;
  const invalidate = () => {
    if (stopped || pending) return;
    pending = setTimeout(() => {
      pending = undefined;
      if (!stopped) refresh();
    }, 400);
  };
  async function start() {
    const {
      data: { session },
    } = await client.auth.getSession();
    if (stopped || !session || session.access_token !== token) return;
    status("Connecting…");
    await client.realtime.setAuth();
    if (stopped) return;
    channel = client
      .channel("desk-" + tenant)
      .on(
        "postgres_changes",
        {
          event: "INSERT",
          schema: "public",
          table: "rescue_signals",
          filter: "tenant=eq." + tenant,
        },
        invalidate,
      )
      .subscribe((state) => {
        if (stopped) return;
        status(
          state === "SUBSCRIBED" ? "Realtime connected" : "Polling fallback",
        );
        if (state === "SUBSCRIBED") invalidate();
      });
  }
  void start().catch(() => {
    if (!stopped) status("Polling fallback");
  });
  return () => {
    stopped = true;
    clearTimeout(pending);
    if (channel) void client.removeChannel(channel);
  };
}
