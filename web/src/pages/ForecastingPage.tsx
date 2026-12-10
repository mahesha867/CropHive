import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { TrendingUp } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useLanguage } from "../context/LanguageContext";

interface ForecastItem {
  id: number;
  model_version: string;
  crop_name: string;
  state: string;
  unit: string;
  target_week: string;
  horizon_weeks: number;
  predicted_demand: string;
  lower_bound: string;
  upper_bound: string;
  is_synthetic_demo: boolean;
}

interface ForecastModelMetrics {
  version: string;
  algorithm: string;
  dataset_label: string;
  baseline_mae: number;
  model_mae: number;
  model_rmse: number;
  model_mape_pct: number;
  beats_baseline: boolean;
  is_synthetic_demo: boolean;
}

export function ForecastingPage() {
  const { t } = useLanguage();
  const [cropFilter, setCropFilter] = useState("Tomato");

  const metricsQuery = useQuery<ForecastModelMetrics>({
    queryKey: ["forecast-model"],
    queryFn: () => apiFetch<ForecastModelMetrics>("/forecasts/models/"),
    retry: false,
  });

  const forecastsQuery = useQuery<{ results: ForecastItem[] }>({
    queryKey: ["forecasts", cropFilter],
    queryFn: () =>
      apiFetch<{ results: ForecastItem[] }>(
        `/forecasts/?crop_name=${encodeURIComponent(cropFilter)}`
      ),
  });

  const rows = (forecastsQuery.data?.results ?? []).map((f) => ({
    label: `${f.state} (W+${f.horizon_weeks})`,
    predicted: Number(f.predicted_demand),
    lower: Number(f.lower_bound),
    upper: Number(f.upper_bound),
    unit: f.unit,
    target_week: f.target_week,
  }));

  return (
    <div className="space-y-6">
      <div className="glass-panel rounded-2xl p-4 text-xs text-[#133C29]">
        <strong>{t.forecastNoticeTitle}</strong> {t.forecastNoticeBody}
      </div>

      {metricsQuery.data && (
        <div className="grid gap-4 sm:grid-cols-4">
          <div className="glass-panel rounded-2xl p-4 shadow-xs">
            <div className="text-xs text-[#2D6A4F]">{t.modelVersion}</div>
            <div className="mt-1 text-sm font-bold text-[#133C29]">
              {metricsQuery.data.version}
            </div>
          </div>
          <div className="glass-panel rounded-2xl p-4 shadow-xs">
            <div className="text-xs text-[#2D6A4F]">{t.modelMaeVsBase}</div>
            <div className="mt-1 text-sm font-bold text-[#133C29]">
              {metricsQuery.data.model_mae} vs {metricsQuery.data.baseline_mae}
            </div>
          </div>
          <div className="glass-panel rounded-2xl p-4 shadow-xs">
            <div className="text-xs text-[#2D6A4F]">{t.rmseMape}</div>
            <div className="mt-1 text-sm font-bold text-[#133C29]">
              {metricsQuery.data.model_rmse} ({metricsQuery.data.model_mape_pct}%)
            </div>
          </div>
          <div className="glass-panel rounded-2xl p-4 shadow-xs">
            <div className="text-xs text-[#2D6A4F]">{t.beatsBaseline}</div>
            <div className="mt-1 text-sm font-bold text-[#2D6A4F]">
              {metricsQuery.data.beats_baseline ? t.yes : t.no}
            </div>
          </div>
        </div>
      )}

      <div className="glass-panel rounded-2xl p-6 shadow-xs">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-[#2D6A4F]" />
            <h2 className="text-base font-bold text-[#133C29]">
              {t.forecastHeading}
            </h2>
          </div>
          <select
            value={cropFilter}
            onChange={(e) => setCropFilter(e.target.value)}
            className="rounded-lg border border-[#C3D6C9] bg-white px-3 py-1.5 text-sm"
          >
            <option value="Tomato">Tomato</option>
            <option value="Onion">Onion</option>
            <option value="Paddy (Ponni)">Paddy (Ponni)</option>
          </select>
        </div>

        {rows.length === 0 ? (
          <p className="py-10 text-center text-sm text-[#5C665E]">
            {t.noForecasts}
          </p>
        ) : (
          <div className="mt-6 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rows}>
                <CartesianGrid strokeDasharray="3 3" stroke="#D4E4D9" />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#133C29" }} />
                <YAxis tick={{ fontSize: 11, fill: "#133C29" }} />
                <Tooltip />
                <Bar dataKey="predicted" name={t.predictedDemand} fill="#2D6A4F" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </div>
  );
}
