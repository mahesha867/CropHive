import { useQuery } from "@tanstack/react-query";
import { Truck } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useLanguage } from "../context/LanguageContext";

interface ShipmentStopItem {
  id: number;
  stop_type: string;
  sequence: number;
  location_label: string;
}

interface ShipmentItem {
  id: number;
  vehicle_reg: string | null;
  total_load_kg: string;
  status: string;
  route_method: string;
  estimated_distance_km: string | null;
  estimated_duration_hours: string | null;
  stops: ShipmentStopItem[];
}

export function LogisticsPage() {
  const { t } = useLanguage();
  const { data, isLoading } = useQuery<{ results: ShipmentItem[] }>({
    queryKey: ["shipments"],
    queryFn: () => apiFetch<{ results: ShipmentItem[] }>("/shipments/"),
  });

  if (isLoading) {
    return <div className="py-10 text-center text-sm text-[#5C665E]">{t.loadingShipments}</div>;
  }

  const shipments = data?.results ?? [];

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        <Truck className="h-5 w-5 text-[#2D6A4F]" />
        <h2 className="text-base font-bold text-[#133C29]">
          {t.logisticsHeading}
        </h2>
      </div>

      {shipments.length === 0 ? (
        <div className="glass-panel rounded-2xl p-8 text-center text-sm text-[#2D6A4F]">
          {t.noShipments}
        </div>
      ) : (
        shipments.map((s) => (
          <div key={s.id} className="glass-panel rounded-2xl p-5 shadow-xs">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#D4E4D9] pb-3">
              <div>
                <span className="text-sm font-bold text-[#133C29]">
                  {t.shipmentLabel} #{s.id} {s.vehicle_reg ? `• ${s.vehicle_reg}` : ""}
                </span>
                <div className="text-xs text-[#2D6A4F]">
                  {t.loadLabel}: {s.total_load_kg} kg • {t.distanceShort}: {s.estimated_distance_km ?? "N/A"} km
                  ({s.estimated_duration_hours ?? "N/A"} hrs)
                </div>
              </div>
              <div className="flex items-center gap-2 text-xs">
                <span className="rounded border border-[#D4E4D9] bg-white px-2 py-0.5 font-medium text-[#2D6A4F]">
                  {t.routeLabel}: {s.route_method}
                </span>
                <span className="rounded bg-[#EAF2EC] px-2 py-0.5 font-semibold text-[#133C29]">
                  {s.status}
                </span>
              </div>
            </div>
            <div className="mt-3 space-y-1 text-xs text-[#133C29]">
              {s.stops.map((st) => (
                <div key={st.id}>
                  {st.sequence}. [{st.stop_type}] {st.location_label}
                </div>
              ))}
            </div>
          </div>
        ))
      )}
    </div>
  );
}
