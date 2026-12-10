import { useQuery } from "@tanstack/react-query";
import { Layers } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useLanguage } from "../context/LanguageContext";

interface AggregationItem {
  id: number;
  title: string;
  crop_name: string;
  quality_grade: string;
  unit: string;
  target_quantity: string;
  combined_quantity: string;
  destination_district: string;
  destination_state: string;
  status: string;
  contributions: Array<{
    id: number;
    farmer_username: string;
    quantity_contributed: string;
  }>;
}

export function AggregationsPage() {
  const { t } = useLanguage();
  const { data, isLoading } = useQuery<{ results: AggregationItem[] }>({
    queryKey: ["aggregations"],
    queryFn: () => apiFetch<{ results: AggregationItem[] }>("/aggregations/"),
  });

  if (isLoading) {
    return <div className="py-10 text-center text-sm text-[#5C665E]">{t.loadingAgg}</div>;
  }

  const items = data?.results ?? [];

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        <Layers className="h-5 w-5 text-[#2D6A4F]" />
        <h2 className="text-base font-bold text-[#133C29]">
          {t.aggHeading}
        </h2>
      </div>
      {items.length === 0 ? (
        <div className="glass-panel rounded-2xl p-8 text-center text-sm text-[#2D6A4F]">
          {t.noAgg}
        </div>
      ) : (
        items.map((agg) => (
          <div key={agg.id} className="glass-panel rounded-2xl p-5 shadow-xs">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="text-sm font-bold text-[#133C29]">{agg.title}</h3>
                <p className="text-xs text-[#2D6A4F]">
                  {agg.crop_name} ({t.gradeLabel} {agg.quality_grade}) • {agg.combined_quantity}/
                  {agg.target_quantity} {agg.unit} • {t.destLabel}: {agg.destination_district},{" "}
                  {agg.destination_state}
                </p>
              </div>
              <span className="rounded bg-[#EAF2EC] px-2.5 py-1 text-xs font-semibold text-[#133C29]">
                {agg.status}
              </span>
            </div>
          </div>
        ))
      )}
    </div>
  );
}
