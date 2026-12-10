import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Calculator } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useLanguage } from "../context/LanguageContext";

interface CropOption {
  id: number;
  name: string;
  default_unit: string;
}

interface PriceAdvisoryResponse {
  crop_name: string;
  quality_grade: string;
  unit: string;
  distance_km: string;
  reference_mandi_price: string;
  msp_price: string | null;
  estimated_transport_cost: string;
  estimated_operational_deductions: string;
  recommended_farmer_floor_price: string;
  suggested_buyer_range: { min: string; max: string };
  source: string;
  reference_recorded_at: string;
  is_simulated: boolean;
  is_estimated: boolean;
  explanation: string;
}

export function PricingAdvisorPage() {
  const { t } = useLanguage();
  const [cropId, setCropId] = useState("");
  const [grade, setGrade] = useState("A");
  const [unit, setUnit] = useState("kg");
  const [stateName, setStateName] = useState("Tamil Nadu");
  const [distanceKm, setDistanceKm] = useState("50");

  const cropsQuery = useQuery<{ results: CropOption[] }>({
    queryKey: ["crops"],
    queryFn: () => apiFetch<{ results: CropOption[] }>("/crops/"),
  });

  const advisorMutation = useMutation({
    mutationFn: () =>
      apiFetch<PriceAdvisoryResponse>("/pricing/recommend/", {
        method: "POST",
        body: JSON.stringify({
          crop: Number(cropId),
          quality_grade: grade,
          unit,
          state: stateName,
          distance_km: distanceKm,
        }),
      }),
  });

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="glass-panel rounded-2xl p-6 shadow-xs">
        <div className="flex items-center gap-2">
          <Calculator className="h-5 w-5 text-[#2D6A4F]" />
          <h2 className="text-base font-bold text-[#133C29]">
            {t.pricingTitle}
          </h2>
        </div>
        <p className="mt-1 text-xs text-[#2D6A4F]">
          {t.pricingDesc}
        </p>

        <div className="mt-4 space-y-3 text-sm">
          <div>
            <label className="block text-xs font-medium text-[#133C29]">{t.cropLabel}</label>
            <select
              value={cropId}
              onChange={(e) => setCropId(e.target.value)}
              className="mt-1 w-full rounded-lg border border-[#C3D6C9] bg-white px-3 py-2"
            >
              <option value="">{t.selectCrop}</option>
              {cropsQuery.data?.results.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">{t.gradeLabel}</label>
              <select
                value={grade}
                onChange={(e) => setGrade(e.target.value)}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2"
              >
                <option value="A">{t.gradeA}</option>
                <option value="B">{t.gradeB}</option>
                <option value="C">{t.gradeC}</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">{t.unitLabel}</label>
              <select
                value={unit}
                onChange={(e) => setUnit(e.target.value)}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2"
              >
                <option value="kg">kg</option>
                <option value="quintal">quintal</option>
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">{t.stateLabel}</label>
              <input
                value={stateName}
                onChange={(e) => setStateName(e.target.value)}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">
                {t.distanceLabel}
              </label>
              <input
                type="number"
                value={distanceKm}
                onChange={(e) => setDistanceKm(e.target.value)}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2"
              />
            </div>
          </div>
          <button
            type="button"
            disabled={!cropId || advisorMutation.isPending}
            onClick={() => advisorMutation.mutate()}
            className="w-full rounded-lg bg-[#133C29] px-4 py-3 text-sm font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F] disabled:opacity-50"
          >
            {advisorMutation.isPending ? t.calculating : t.calculatePrice}
          </button>
        </div>
      </div>

      <div className="glass-panel rounded-2xl p-6 shadow-xs">
        <h3 className="text-base font-bold text-[#133C29]">{t.priceBreakdown}</h3>
        {advisorMutation.isError && (
          <p className="mt-3 text-xs text-red-700">
            {advisorMutation.error instanceof Error
              ? advisorMutation.error.message
              : "Calculation failed"}
          </p>
        )}
        {!advisorMutation.data ? (
          <p className="mt-4 text-sm text-[#5C665E]">
            {t.pricePrompt}
          </p>
        ) : (
          <div className="mt-4 space-y-3 text-xs">
            <div className="flex justify-between border-b border-[#E2DFD7] pb-2">
              <span className="text-[#5C665E]">{t.refMandiModal}</span>
              <span className="font-semibold">
                ₹{advisorMutation.data.reference_mandi_price}/{advisorMutation.data.unit}
              </span>
            </div>
            <div className="flex justify-between border-b border-[#E2DFD7] pb-2">
              <span className="text-[#5C665E]">{t.mspRef}</span>
              <span className="font-semibold">
                {advisorMutation.data.msp_price
                  ? `₹${advisorMutation.data.msp_price}/${advisorMutation.data.unit}`
                  : t.notApplicable}
              </span>
            </div>
            <div className="flex justify-between border-b border-[#E2DFD7] pb-2">
              <span className="text-[#5C665E]">{t.estTransport}</span>
              <span>
                ₹{advisorMutation.data.estimated_transport_cost}/{advisorMutation.data.unit}
              </span>
            </div>
            <div className="flex justify-between border-b border-[#E2DFD7] pb-2">
              <span className="text-[#5C665E]">{t.estOps}</span>
              <span>
                ₹{advisorMutation.data.estimated_operational_deductions}/
                {advisorMutation.data.unit}
              </span>
            </div>
            <div className="flex justify-between rounded-lg bg-[#2D6A4F] p-3 text-sm font-semibold text-[#FFFFFF]">
              <span>{t.recFloorPrice}</span>
              <span>
                ₹{advisorMutation.data.recommended_farmer_floor_price}/
                {advisorMutation.data.unit}
              </span>
            </div>
            <div className="flex justify-between glass-subtle rounded-xl p-3 text-xs font-medium text-[#133C29]">
              <span>{t.suggestedBuyerRange}</span>
              <span>
                ₹{advisorMutation.data.suggested_buyer_range.min} – ₹
                {advisorMutation.data.suggested_buyer_range.max}/{advisorMutation.data.unit}
              </span>
            </div>
            <p className="rounded-lg border border-[#D4E4D9] bg-white p-3 text-[11px] text-[#133C29]">
              {advisorMutation.data.explanation} {t.sourceLabel}: {advisorMutation.data.source}{" "}
              {advisorMutation.data.is_simulated && `(${t.simulated})`}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
