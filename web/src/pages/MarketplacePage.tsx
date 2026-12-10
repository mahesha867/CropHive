import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Search, MapPin, ShieldCheck, Loader2, AlertCircle } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";

export interface CropListingItem {
  id: number;
  crop: number;
  crop_name: string;
  category_name: string;
  variety: string;
  farmer_username: string;
  farmer_verified: string;
  quantity_total: string;
  quantity_available: string;
  unit: string;
  expected_price_per_unit: string;
  harvest_date: string;
  available_from: string;
  district: string;
  state: string;
  quality_grade: string;
  status: string;
  description: string;
  images?: Array<{ id: number; image: string; caption: string }>;
  reference_price: {
    market_name: string;
    modal_price: string;
    msp_price: string | null;
    unit: string;
    source: string;
    recorded_at: string;
    is_simulated: boolean;
  } | null;
}

function getCropImage(item: CropListingItem): string {
  if (item.images && item.images.length > 0 && item.images[0].image) {
    return item.images[0].image;
  }
  const lower = item.crop_name.toLowerCase();
  if (lower.includes("tomato")) return "/images/crop-tomato.jpg";
  if (lower.includes("onion")) return "/images/crop-onion.jpg";
  if (lower.includes("paddy") || lower.includes("rice")) return "/images/crop-paddy.jpg";
  return "/images/hero-farm.jpg";
}

interface PaginatedResponse<T> {
  count: number;
  results: T[];
}

export function MarketplacePage() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [district, setDistrict] = useState("");
  const [grade, setGrade] = useState("");
  const [ordering, setOrdering] = useState("-created_at");
  const [selected, setSelected] = useState<CropListingItem | null>(null);
  const [orderQty, setOrderQty] = useState("10");
  const [orderMsg, setOrderMsg] = useState<string | null>(null);

  const orderMutation = useMutation({
    mutationFn: ({ listingId, quantity }: { listingId: number; quantity: string }) =>
      apiFetch("/orders/", {
        method: "POST",
        body: JSON.stringify({
          items: [{ listing_id: listingId, quantity }],
        }),
      }),
      onSuccess: () => {
      setOrderMsg(t.orderSuccess);
      void queryClient.invalidateQueries({ queryKey: ["listings"] });
      void queryClient.invalidateQueries({ queryKey: ["orders"] });
    },
    onError: (err) => {
      setOrderMsg(err instanceof Error ? err.message : "Order failed");
    },
  });

  const params = new URLSearchParams();
  if (search) params.set("search", search);
  if (district) params.set("district", district);
  if (grade) params.set("quality_grade", grade);
  if (ordering) params.set("ordering", ordering);

  const { data, isLoading, isError, error } = useQuery<PaginatedResponse<CropListingItem>>({
    queryKey: ["listings", search, district, grade, ordering],
    queryFn: () => apiFetch<PaginatedResponse<CropListingItem>>(`/listings/?${params.toString()}`),
  });

  return (
    <div className="space-y-6">
      {/* Reference-inspired Hero Banner */}
      <div className="relative overflow-hidden rounded-2xl border border-white/60 shadow-sm">
        <img
          src="/images/hero-farm.jpg"
          alt="Fresh Farm Produce"
          className="h-44 w-full object-cover sm:h-52"
        />
        <div className="absolute inset-0 flex flex-col justify-center bg-gradient-to-r from-[#133C29]/90 via-[#133C29]/65 to-transparent p-6">
          <span className="inline-block w-fit rounded-full bg-white/20 px-3 py-1 text-[11px] font-medium text-white backdrop-blur-xs">
            SIH26033 • Farm-to-Buyer
          </span>
          <h2 className="mt-2 max-w-lg text-xl font-bold text-white sm:text-2xl">
            {t.appTitle} — {t.marketplace}
          </h2>
          <p className="mt-1 max-w-md text-xs text-[#D8EBDF] sm:text-sm">
            {t.appSubtitle}
          </p>
        </div>
      </div>

      <div className="glass-panel rounded-2xl p-4 shadow-xs">
        <div className="grid gap-3 md:grid-cols-4">
          <div className="relative">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-[#2D6A4F]" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={t.searchPlaceholder}
              className="w-full rounded-lg border border-[#C3D6C9] bg-white py-2 pl-9 pr-3 text-sm"
            />
          </div>
          <input
            value={district}
            onChange={(e) => setDistrict(e.target.value)}
            placeholder={t.districtPlaceholder}
            className="w-full rounded-lg border border-[#C3D6C9] bg-white px-3 py-2 text-sm"
          />
          <select
            value={grade}
            onChange={(e) => setGrade(e.target.value)}
            className="w-full rounded-lg border border-[#C3D6C9] bg-white px-3 py-2 text-sm"
          >
            <option value="">{t.allGrades}</option>
            <option value="A">{t.gradeA}</option>
            <option value="B">{t.gradeB}</option>
            <option value="C">{t.gradeC}</option>
          </select>
          <select
            value={ordering}
            onChange={(e) => setOrdering(e.target.value)}
            className="w-full rounded-lg border border-[#C3D6C9] bg-white px-3 py-2 text-sm"
          >
            <option value="-created_at">{t.sortNewest}</option>
            <option value="expected_price_per_unit">{t.sortPriceAsc}</option>
            <option value="-expected_price_per_unit">{t.sortPriceDesc}</option>
            <option value="-quantity_available">{t.sortQtyDesc}</option>
          </select>
        </div>
      </div>

      {isLoading && (
        <div className="flex items-center justify-center py-12 text-sm text-[#5C665E]">
          <Loader2 className="mr-2 h-4 w-4 animate-spin" /> {t.loadingListings}
        </div>
      )}

      {isError && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
          <AlertCircle className="h-4 w-4" />
          {error instanceof Error ? error.message : "Failed to load listings"}
        </div>
      )}

      {data && data.results.length === 0 && (
        <div className="glass-panel rounded-2xl p-8 text-center text-sm text-[#2D6A4F]">
          {t.noListings}
        </div>
      )}

      {data && data.results.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {data.results.map((item) => (
            <div
              key={item.id}
              className="glass-panel flex flex-col justify-between overflow-hidden rounded-2xl shadow-xs hover:border-[#2D6A4F]"
            >
              <div>
                <div className="relative h-40 w-full overflow-hidden">
                  <img
                    src={getCropImage(item)}
                    alt={item.crop_name}
                    className="h-full w-full object-cover"
                  />
                  <span className="absolute right-3 top-3 rounded-full bg-white/90 px-2.5 py-1 text-xs font-semibold text-[#133C29] shadow-xs">
                    {t.gradeLabel} {item.quality_grade}
                  </span>
                </div>
                <div className="p-5 pb-0">
                  <div>
                    <span className="text-xs font-medium text-[#2D6A4F]">
                      {item.category_name}
                    </span>
                    <h3 className="text-base font-semibold text-[#133C29]">
                      {item.crop_name} {item.variety ? `— ${item.variety}` : ""}
                    </h3>
                  </div>

                  <div className="mt-3 flex items-center gap-1.5 text-xs text-[#2D6A4F]">
                    <MapPin className="h-3.5 w-3.5 text-[#2D6A4F]" />
                    {item.district}, {item.state}
                  </div>

                  <div className="mt-3 grid grid-cols-2 gap-2 glass-subtle rounded-xl p-3 text-xs">
                    <div>
                      <div className="text-[#2D6A4F]">{t.expectedPrice}</div>
                      <div className="mt-0.5 text-sm font-bold text-[#133C29]">
                        ₹{item.expected_price_per_unit} / {item.unit}
                      </div>
                    </div>
                    <div>
                      <div className="text-[#2D6A4F]">{t.available}</div>
                      <div className="mt-0.5 text-sm font-bold text-[#133C29]">
                        {item.quantity_available} {item.unit}
                      </div>
                    </div>
                  </div>

                  {item.reference_price && (
                    <div className="mt-2.5 rounded-md border border-[#D4E4D9] bg-white px-2.5 py-1.5 text-[11px] text-[#133C29]">
                      {t.refMandi} ({item.reference_price.market_name}): ₹
                      {item.reference_price.modal_price}/{item.reference_price.unit}
                      {item.reference_price.is_simulated && (
                        <span className="ml-1 font-medium text-[#2D6A4F]">({t.simulated})</span>
                      )}
                    </div>
                  )}
                </div>
              </div>

              <div className="mx-5 mb-5 mt-4 flex items-center justify-between border-t border-[#D4E4D9] pt-3">
                <span className="inline-flex items-center gap-1 text-xs text-[#2D6A4F]">
                  <ShieldCheck className="h-3.5 w-3.5 text-[#2D6A4F]" />
                  {item.farmer_username}
                </span>
                <button
                  type="button"
                  onClick={() => setSelected(item)}
                  className="rounded-lg bg-[#133C29] px-3.5 py-1.5 text-xs font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F]"
                >
                  {t.viewDetails}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {selected && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/45 p-4">
          <div className="w-full max-w-lg glass-panel rounded-2xl p-6 shadow-lg">
            <div className="flex items-start justify-between">
              <div>
                <h3 className="text-lg font-bold text-[#133C29]">
                  {selected.crop_name} ({selected.variety || "Standard"})
                </h3>
                <p className="text-xs text-[#2D6A4F]">
                  {t.seller}: {selected.farmer_username} • {selected.district}, {selected.state}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setSelected(null)}
                className="rounded-md border border-[#C3D6C9] bg-[#EAF2EC] px-2.5 py-1 text-xs font-medium text-[#133C29]"
              >
                {t.close}
              </button>
            </div>

            <p className="mt-4 text-sm text-[#14281D]">
              {selected.description || t.noDescription}
            </p>

            <div className="mt-4 grid grid-cols-2 gap-3 glass-subtle rounded-xl p-3 text-xs text-[#133C29]">
              <div>{t.priceLabel}: ₹{selected.expected_price_per_unit} / {selected.unit}</div>
              <div>{t.available}: {selected.quantity_available} {selected.unit}</div>
              <div>{t.harvestDate}: {selected.harvest_date}</div>
              <div>{t.availableFrom}: {selected.available_from}</div>
            </div>

            {selected.reference_price && (
              <div className="mt-3 rounded-lg border border-[#D4E4D9] bg-white p-3 text-xs text-[#133C29]">
                {t.referenceLabel}: ₹{selected.reference_price.modal_price}/{selected.reference_price.unit} —{" "}
                {selected.reference_price.market_name} ({selected.reference_price.source})
                {selected.reference_price.msp_price && (
                  <span> • {t.mspLabel}: ₹{selected.reference_price.msp_price}</span>
                )}
              </div>
            )}

            {user?.role === "BUYER" && (
              <div className="mt-4 border-t border-[#D4E4D9] pt-4">
                <label className="block text-xs font-medium text-[#133C29]">
                  {t.orderQuantity} ({selected.unit})
                </label>
                <div className="mt-1.5 flex gap-2">
                  <input
                    type="number"
                    step="0.01"
                    min="0.01"
                    max={selected.quantity_available}
                    value={orderQty}
                    onChange={(e) => setOrderQty(e.target.value)}
                    className="w-32 rounded-lg border border-[#C3D6C9] bg-white px-3 py-2 text-sm"
                  />
                  <button
                    type="button"
                    disabled={orderMutation.isPending}
                    onClick={() => {
                      setOrderMsg(null);
                      orderMutation.mutate({
                        listingId: selected.id,
                        quantity: orderQty,
                      });
                    }}
                    className="rounded-lg bg-[#133C29] px-5 py-2 text-xs font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F]"
                  >
                    {orderMutation.isPending ? t.placingOrder : t.placeOrder}
                  </button>
                </div>
                {orderMsg && (
                  <p className="mt-2 text-xs font-medium text-[#2D6A4F]">{orderMsg}</p>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
