import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Mic } from "lucide-react";
import { apiFetch } from "../lib/api";
import { CropListingItem } from "./MarketplacePage";
import { useLanguage } from "../context/LanguageContext";

interface CropOption {
  id: number;
  name: string;
  default_unit: string;
}

const createListingSchema = z.object({
  crop: z.coerce.number().positive("Select a crop"),
  variety: z.string().optional(),
  quantity_total: z.string().min(1, "Quantity is required"),
  unit: z.enum(["kg", "quintal", "ton"]),
  expected_price_per_unit: z.string().min(1, "Expected price is required"),
  harvest_date: z.string().min(1, "Harvest date is required"),
  available_from: z.string().min(1, "Availability date is required"),
  district: z.string().min(2, "District is required"),
  state: z.string().min(2, "State is required"),
  quality_grade: z.enum(["A", "B", "C", "UNGRADED"]),
  description: z.string().optional(),
});

type CreateListingValues = z.infer<typeof createListingSchema>;

export function FarmerListingsPage() {
  const { t } = useLanguage();
  const queryClient = useQueryClient();
  const [formError, setFormError] = useState<string | null>(null);
  const [voiceNote, setVoiceNote] = useState<string | null>(null);

  const handleVoiceAssist = () => {
    const SpeechRec =
      (window as unknown as Record<string, unknown>).SpeechRecognition ??
      (window as unknown as Record<string, unknown>).webkitSpeechRecognition;
    if (typeof SpeechRec !== "function") {
      setVoiceNote(t.voiceUnavailable);
      return;
    }
    try {
      const rec = new (SpeechRec as new () => {
        lang: string;
        onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
        onerror: () => void;
        start: () => void;
      })();
      rec.lang = "en-IN";
      rec.onresult = (event) => {
        const text = event.results[0]?.[0]?.transcript ?? "";
        if (text) {
          form.setValue("description", text);
          setVoiceNote(`${t.voiceConfirmPrefix} "${text}". ${t.voiceConfirmSuffix}`);
        }
      };
      rec.onerror = () => {
        setVoiceNote("Voice capture failed; please enter details manually.");
      };
      rec.start();
    } catch {
      setVoiceNote("Voice capture unavailable; please enter details manually.");
    }
  };

  const cropsQuery = useQuery<{ results: CropOption[] }>({
    queryKey: ["crops"],
    queryFn: () => apiFetch<{ results: CropOption[] }>("/crops/"),
  });

  const listingsQuery = useQuery<{ results: CropListingItem[] }>({
    queryKey: ["farmer-listings"],
    queryFn: () => apiFetch<{ results: CropListingItem[] }>("/listings/"),
  });

  const form = useForm<CreateListingValues>({
    defaultValues: {
      unit: "kg",
      quality_grade: "UNGRADED",
      harvest_date: new Date().toISOString().slice(0, 10),
      available_from: new Date().toISOString().slice(0, 10),
    },
  });

  const createMutation = useMutation({
    mutationFn: (payload: CreateListingValues) =>
      apiFetch<CropListingItem>("/listings/", {
        method: "POST",
        body: JSON.stringify(payload),
      }),
    onSuccess: () => {
      form.reset();
      void queryClient.invalidateQueries({ queryKey: ["farmer-listings"] });
      void queryClient.invalidateQueries({ queryKey: ["listings"] });
    },
    onError: (err) => {
      setFormError(err instanceof Error ? err.message : "Could not create listing");
    },
  });

  const submitMutation = useMutation({
    mutationFn: (id: number) =>
      apiFetch<CropListingItem>(`/listings/${id}/submit/`, { method: "POST" }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["farmer-listings"] });
      void queryClient.invalidateQueries({ queryKey: ["listings"] });
    },
  });

  const onSubmit = (values: CreateListingValues) => {
    setFormError(null);
    const parsed = createListingSchema.safeParse(values);
    if (!parsed.success) {
      setFormError(parsed.error.issues[0]?.message ?? "Invalid listing fields");
      return;
    }
    createMutation.mutate(parsed.data);
  };

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="glass-panel rounded-2xl p-5 shadow-xs">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-base font-bold text-[#133C29]">{t.createListingTitle}</h2>
          <button
            type="button"
            onClick={handleVoiceAssist}
            className="inline-flex items-center gap-1 rounded-lg border border-[#C3D6C9] bg-[#EAF2EC] px-2.5 py-1 text-xs font-medium text-[#133C29] hover:bg-[#DCECE1]"
          >
            <Mic className="h-3.5 w-3.5" />
            {t.voiceDraft}
          </button>
        </div>
        {voiceNote && (
          <div className="mt-2 rounded-lg border border-amber-200 bg-amber-50 p-2.5 text-xs text-amber-900">
            {voiceNote}
          </div>
        )}
        {formError && (
          <div className="mt-3 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800">
            {formError}
          </div>
        )}
        <form onSubmit={form.handleSubmit(onSubmit)} className="mt-4 space-y-3">
          <div>
            <label className="block text-xs font-medium text-[#5C665E]">{t.cropLabel}</label>
            <select
              {...form.register("crop")}
              className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
            >
              <option value="">{t.selectCrop}</option>
              {cropsQuery.data?.results.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">{t.quantityLabel}</label>
              <input
                type="number"
                step="0.01"
                {...form.register("quantity_total")}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">{t.unitLabel}</label>
              <select
                {...form.register("unit")}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
              >
                <option value="kg">kg</option>
                <option value="quintal">quintal</option>
                <option value="ton">ton</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-[#5C665E]">
              {t.expectedPricePerUnit}
            </label>
            <input
              type="number"
              step="0.01"
              {...form.register("expected_price_per_unit")}
              className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
            />
          </div>
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">{t.districtLabel}</label>
              <input
                {...form.register("district")}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">{t.stateLabel}</label>
              <input
                {...form.register("state")}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">{t.harvestDate}</label>
              <input
                type="date"
                {...form.register("harvest_date")}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">{t.availableFrom}</label>
              <input
                type="date"
                {...form.register("available_from")}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
              />
            </div>
          </div>
          <button
            type="submit"
            disabled={createMutation.isPending}
            className="w-full rounded-lg bg-[#133C29] px-4 py-3 text-sm font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F]"
          >
            {createMutation.isPending ? t.saving : t.saveDraft}
          </button>
        </form>
      </div>

      <div className="space-y-3 lg:col-span-2">
        <h2 className="text-base font-bold text-[#133C29]">{t.listingsOverview}</h2>
        {listingsQuery.data?.results.map((item) => (
          <div
            key={item.id}
            className="flex flex-wrap items-center justify-between gap-3 glass-panel rounded-2xl p-4 shadow-xs"
          >
            <div>
              <div className="text-sm font-bold text-[#133C29]">
                {item.crop_name} — {item.quantity_available}/{item.quantity_total} {item.unit}
              </div>
              <div className="text-xs text-[#2D6A4F]">
                ₹{item.expected_price_per_unit}/{item.unit} • {item.district}, {item.state} •{" "}
                <span className="font-semibold text-[#133C29]">{item.status}</span>
              </div>
            </div>
            {item.status === "DRAFT" && (
              <button
                type="button"
                onClick={() => submitMutation.mutate(item.id)}
                className="rounded-lg bg-[#133C29] px-3.5 py-1.5 text-xs font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F]"
              >
                {t.submitVerification}
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
