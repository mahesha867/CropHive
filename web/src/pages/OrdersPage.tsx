import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Loader2, PackageCheck } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";

interface OrderItemRecord {
  id: number;
  crop_name: string;
  unit: string;
  farmer_username: string;
  quantity: string;
  unit_price: string;
  line_total: string;
}

interface OrderEventRecord {
  id: number;
  actor_username: string | null;
  from_status: string;
  to_status: string;
  notes: string;
  created_at: string;
}

interface OrderRecord {
  id: number;
  order_number: string;
  buyer_username: string;
  status: string;
  total_amount: string;
  delivery_district: string;
  delivery_state: string;
  items: OrderItemRecord[];
  events: OrderEventRecord[];
  created_at: string;
}

export function OrdersPage() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery<{ results: OrderRecord[] }>({
    queryKey: ["orders"],
    queryFn: () => apiFetch<{ results: OrderRecord[] }>("/orders/"),
  });

  const transitionMutation = useMutation({
    mutationFn: ({ id, to_status }: { id: number; to_status: string }) =>
      apiFetch<OrderRecord>(`/orders/${id}/transition/`, {
        method: "POST",
        body: JSON.stringify({ to_status }),
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["orders"] });
      void queryClient.invalidateQueries({ queryKey: ["listings"] });
    },
  });

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12 text-sm text-[#5C665E]">
        <Loader2 className="mr-2 h-4 w-4 animate-spin" /> {t.loadingOrders}
      </div>
    );
  }

  const orders = data?.results ?? [];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-bold text-[#133C29]">
          {t.ordersHeading}
        </h2>
        <span className="text-xs text-[#2D6A4F]">{orders.length} {t.orderCountLabel}</span>
      </div>

      {orders.length === 0 ? (
        <div className="glass-panel rounded-2xl p-8 text-center text-sm text-[#2D6A4F]">
          {t.noOrders}
        </div>
      ) : (
        orders.map((order) => (
          <div
            key={order.id}
            className="glass-panel rounded-2xl p-5 shadow-xs"
          >
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#D4E4D9] pb-3">
              <div className="flex items-center gap-2">
                <PackageCheck className="h-4 w-4 text-[#2D6A4F]" />
                <span className="text-sm font-bold text-[#133C29]">
                  {order.order_number}
                </span>
                <span className="rounded bg-[#EAF2EC] px-2 py-0.5 text-xs font-semibold text-[#2D6A4F]">
                  {order.status}
                </span>
              </div>
              <div className="text-sm font-bold text-[#133C29]">
                ₹{order.total_amount}
              </div>
            </div>

            <div className="mt-3 space-y-1 text-xs text-[#2D6A4F]">
              {order.items.map((it) => (
                <div key={it.id} className="flex justify-between">
                  <span>
                    {it.crop_name} ({it.quantity} {it.unit} @ ₹{it.unit_price}) — {t.farmerLabel}:{" "}
                    {it.farmer_username}
                  </span>
                  <span className="font-semibold text-[#133C29]">₹{it.line_total}</span>
                </div>
              ))}
            </div>

            <div className="mt-3 flex flex-wrap items-center justify-between gap-2 pt-2">
              <div className="text-[11px] text-[#2D6A4F]">
                {t.deliverTo}: {order.delivery_district}, {order.delivery_state}
              </div>
              <div className="flex gap-2">
                {user?.role === "FARMER" && order.status === "CREATED" && (
                  <button
                    type="button"
                    onClick={() =>
                      transitionMutation.mutate({ id: order.id, to_status: "CONFIRMED" })
                    }
                    className="rounded-md bg-[#133C29] px-3.5 py-1.5 text-xs font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F]"
                  >
                    {t.confirmOrder}
                  </button>
                )}
                {user?.role === "BUYER" &&
                  ["CREATED", "CONFIRMED"].includes(order.status) && (
                    <button
                      type="button"
                      onClick={() =>
                        transitionMutation.mutate({ id: order.id, to_status: "CANCELLED" })
                      }
                      className="rounded-md border border-red-300 px-3 py-1 text-xs font-medium text-red-700"
                    >
                      {t.cancelOrder}
                    </button>
                  )}
              </div>
            </div>
          </div>
        ))
      )}
    </div>
  );
}
