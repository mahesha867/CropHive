import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ShieldCheck } from "lucide-react";
import { apiFetch } from "../lib/api";
import { CropListingItem } from "./MarketplacePage";
import { useLanguage } from "../context/LanguageContext";

export function FpoVerificationPage() {
  const { t } = useLanguage();
  const queryClient = useQueryClient();
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [grade, setGrade] = useState<"A" | "B" | "C">("A");
  const [remarks, setRemarks] = useState("");
  const [score, setScore] = useState(4);

  const { data } = useQuery<{ results: CropListingItem[] }>({
    queryKey: ["pending-listings"],
    queryFn: () =>
      apiFetch<{ results: CropListingItem[] }>(
        "/listings/?status=PENDING_VERIFICATION"
      ),
  });

  const verifyMutation = useMutation({
    mutationFn: ({
      listingId,
      outcome,
    }: {
      listingId: number;
      outcome: "VERIFIED" | "REJECTED";
    }) =>
      apiFetch("/quality-verifications/", {
        method: "POST",
        body: JSON.stringify({
          listing: listingId,
          checklist_scores: {
            "Freshness & Firmness": score,
            "Size Uniformity": score,
            "Blemish & Pest Free": score,
            "Cleanliness & Sorting": score,
            "Harvest Maturity": score,
          },
          quality_grade: grade,
          outcome,
          remarks,
        }),
      }),
    onSuccess: () => {
      setSelectedId(null);
      setRemarks("");
      void queryClient.invalidateQueries({ queryKey: ["pending-listings"] });
      void queryClient.invalidateQueries({ queryKey: ["listings"] });
    },
  });

  const pending = data?.results ?? [];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-bold text-[#133C29]">
          {t.fpoQueueHeading}
        </h2>
        <span className="text-xs text-[#2D6A4F]">{pending.length} {t.pendingLabel}</span>
      </div>

      {pending.length === 0 ? (
        <div className="glass-panel rounded-2xl p-8 text-center text-sm text-[#2D6A4F]">
          {t.noPendingListings}
        </div>
      ) : (
        pending.map((item) => (
          <div
            key={item.id}
            className="glass-panel rounded-2xl p-5 shadow-xs"
          >
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h3 className="text-sm font-bold text-[#133C29]">
                  {item.crop_name} ({item.quantity_total} {item.unit}) —{" "}
                  {item.farmer_username}
                </h3>
                <p className="text-xs text-[#2D6A4F]">
                  {item.district}, {item.state} • {t.expectedPrice}: ₹{item.expected_price_per_unit}/{item.unit}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setSelectedId(selectedId === item.id ? null : item.id)}
                className="inline-flex items-center gap-1 rounded-lg bg-[#133C29] px-3.5 py-2 text-xs font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F]"
              >
                <ShieldCheck className="h-3.5 w-3.5" />
                {t.inspectGrade}
              </button>
            </div>

            {selectedId === item.id && (
              <div className="mt-4 space-y-3 border-t border-[#D4E4D9] pt-4 text-xs">
                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <label className="block font-medium text-[#5C665E]">
                      {t.checklistScore}
                    </label>
                    <input
                      type="number"
                      min={1}
                      max={5}
                      value={score}
                      onChange={(e) => setScore(Number(e.target.value))}
                      className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-1.5"
                    />
                  </div>
                  <div>
                    <label className="block font-medium text-[#5C665E]">
                      {t.assignedGrade}
                    </label>
                    <select
                      value={grade}
                      onChange={(e) => setGrade(e.target.value as "A" | "B" | "C")}
                      className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-1.5"
                    >
                      <option value="A">{t.gradeA}</option>
                      <option value="B">{t.gradeB}</option>
                      <option value="C">{t.gradeC}</option>
                    </select>
                  </div>
                </div>
                <input
                  value={remarks}
                  onChange={(e) => setRemarks(e.target.value)}
                  placeholder={t.remarksPlaceholder}
                  className="w-full rounded-lg border border-[#D4D0C5] px-3 py-1.5"
                />
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() =>
                      verifyMutation.mutate({ listingId: item.id, outcome: "VERIFIED" })
                    }
                    className="rounded-lg bg-[#2D6A4F] px-4 py-1.5 font-semibold text-white"
                  >
                    {t.approveActivate}
                  </button>
                  <button
                    type="button"
                    onClick={() =>
                      verifyMutation.mutate({ listingId: item.id, outcome: "REJECTED" })
                    }
                    className="rounded-lg border border-red-300 px-4 py-1.5 font-semibold text-red-700"
                  >
                    {t.reject}
                  </button>
                </div>
              </div>
            )}
          </div>
        ))
      )}
    </div>
  );
}
