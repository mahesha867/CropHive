import { useQuery } from "@tanstack/react-query";
import { Warehouse, Landmark } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useLanguage } from "../context/LanguageContext";

interface StorageFacilityItem {
  id: number;
  name: string;
  district: string;
  state: string;
  supported_crops: string;
  available_capacity_kg: string;
  total_capacity_kg: string;
  charge_per_kg_per_day: string;
  is_demo_partner: boolean;
}

export function ServicesPage() {
  const { t } = useLanguage();
  const facilitiesQuery = useQuery<{ results: StorageFacilityItem[] }>({
    queryKey: ["storage-facilities"],
    queryFn: () =>
      apiFetch<{ results: StorageFacilityItem[] }>("/storage-facilities/"),
  });

  const facilities = facilitiesQuery.data?.results ?? [];

  return (
    <div className="space-y-6">
      <div className="glass-panel rounded-2xl p-6 shadow-xs">
        <div className="flex items-center gap-2">
          <Warehouse className="h-5 w-5 text-[#2D6A4F]" />
          <h2 className="text-base font-bold text-[#133C29]">
            {t.coldStorageHeading}
          </h2>
        </div>
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          {facilities.map((f) => (
            <div
              key={f.id}
              className="rounded-lg border border-[#D4E4D9] bg-[#EAF2EC] p-4 text-xs"
            >
              <div className="flex items-start justify-between">
                <span className="text-sm font-bold text-[#133C29]">{f.name}</span>
                {f.is_demo_partner && (
                  <span className="rounded bg-[#2D6A4F] px-2 py-0.5 text-[10px] font-medium text-[#FFFFFF]">
                    {t.demoPartner}
                  </span>
                )}
              </div>
              <p className="mt-1 text-[#2D6A4F]">
                {f.district}, {f.state} • {t.supportedLabel}: {f.supported_crops}
              </p>
              <p className="mt-2 font-semibold text-[#133C29]">
                {t.available}: {f.available_capacity_kg}/{f.total_capacity_kg} kg • ₹
                {f.charge_per_kg_per_day}/kg/day
              </p>
            </div>
          ))}
        </div>
      </div>

      <div className="glass-panel rounded-2xl p-6 shadow-xs">
        <div className="flex items-center gap-2">
          <Landmark className="h-5 w-5 text-[#2D6A4F]" />
          <h2 className="text-base font-bold text-[#133C29]">
            {t.microCreditHeading}
          </h2>
        </div>
        <p className="mt-2 text-xs text-[#2D6A4F]">
          {t.microCreditDesc}
        </p>
      </div>
    </div>
  );
}
