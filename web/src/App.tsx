import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import {
  Sprout,
  ShieldCheck,
  AlertCircle,
  Loader2,
  LogOut,
  Store,
  Calculator,
  TrendingUp,
  Layers,
  Truck,
  Warehouse,
  ClipboardList,
  PackageCheck,
  User as UserIcon,
  Menu,
  X,
} from "lucide-react";
import { apiFetch, HealthResponse } from "./lib/api";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { LanguageProvider, useLanguage } from "./context/LanguageContext";
import { AuthPage } from "./pages/AuthPage";
import { MarketplacePage } from "./pages/MarketplacePage";
import { FarmerListingsPage } from "./pages/FarmerListingsPage";
import { OrdersPage } from "./pages/OrdersPage";
import { FpoVerificationPage } from "./pages/FpoVerificationPage";
import { PricingAdvisorPage } from "./pages/PricingAdvisorPage";
import { AggregationsPage } from "./pages/AggregationsPage";
import { LogisticsPage } from "./pages/LogisticsPage";
import { ForecastingPage } from "./pages/ForecastingPage";
import { ServicesPage } from "./pages/ServicesPage";
import { SupportedLang } from "./i18n/translations";

type TabId =
  | "marketplace"
  | "pricing"
  | "forecasts"
  | "aggregations"
  | "logistics"
  | "services"
  | "listings"
  | "orders"
  | "verify"
  | "account";

function HomeWorkspace() {
  const { user, loading: authLoading, logout } = useAuth();
  const { lang, setLang, t } = useLanguage();
  const [tab, setTab] = useState<TabId>("marketplace");
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const healthQuery = useQuery<HealthResponse>({
    queryKey: ["health"],
    queryFn: () => apiFetch<HealthResponse>("/health/"),
    retry: 1,
  });

  // Live database-backed KPI counts
  const listingsCountQuery = useQuery<{ count: number }>({
    queryKey: ["kpi-listings"],
    queryFn: () => apiFetch<{ count: number }>("/listings/?page_size=1"),
  });
  const cropsCountQuery = useQuery<{ count: number }>({
    queryKey: ["kpi-crops"],
    queryFn: () => apiFetch<{ count: number }>("/crops/?page_size=1"),
  });
  const storageCountQuery = useQuery<{ count: number }>({
    queryKey: ["kpi-storage"],
    queryFn: () => apiFetch<{ count: number }>("/storage-facilities/?page_size=1"),
  });
  const ordersCountQuery = useQuery<{ count: number }>({
    queryKey: ["kpi-orders", user?.id],
    queryFn: () => apiFetch<{ count: number }>("/orders/?page_size=1"),
    enabled: Boolean(user),
  });

  const navItems: Array<{
    id: TabId;
    label: string;
    icon: typeof Store;
    visible: boolean;
  }> = [
    { id: "marketplace", label: t.marketplace, icon: Store, visible: true },
    { id: "pricing", label: t.priceAdvisor, icon: Calculator, visible: true },
    { id: "forecasts", label: t.forecasts, icon: TrendingUp, visible: true },
    { id: "aggregations", label: t.aggregations, icon: Layers, visible: Boolean(user) },
    { id: "logistics", label: t.logistics, icon: Truck, visible: Boolean(user) },
    { id: "listings", label: t.myListings, icon: ClipboardList, visible: user?.role === "FARMER" },
    { id: "verify", label: t.qualityQueue, icon: ShieldCheck, visible: user?.role === "FPO_MANAGER" },
    { id: "orders", label: t.orders, icon: PackageCheck, visible: Boolean(user) },
    { id: "services", label: t.services, icon: Warehouse, visible: true },
  ];

  const visibleNav = navItems.filter((item) => item.visible);

  const selectTab = (id: TabId) => {
    setTab(id);
    setMobileNavOpen(false);
  };

  return (
    <div className="flex min-h-screen flex-col text-[#14281D]">
      <div className="flex flex-1">
        {/* Desktop Sidebar (AgriSmart-inspired Brownie/Coffee Rail) */}
        <aside className="hidden w-64 shrink-0 flex-col justify-between bg-[#133C29] p-5 text-[#FFFFFF] lg:flex">
          <div>
            <div className="flex items-center gap-3 border-b border-[#2D6A4F]/50 pb-5">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#2D6A4F] text-[#FFFFFF] shadow-sm">
                <Sprout className="h-5 w-5" />
              </div>
              <div>
                <div className="text-base font-bold tracking-tight text-[#FFFFFF]">
                  {t.appTitle}
                </div>
                <div className="text-[11px] text-[#B7D4C1]">SIH26033 • Mavericks</div>
              </div>
            </div>

            <nav className="mt-6 space-y-1.5">
              {visibleNav.map((item) => {
                const Icon = item.icon;
                const active = tab === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => selectTab(item.id)}
                    className={`flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-left text-xs font-medium ${
                      active
                        ? "bg-[#2D6A4F] text-[#FFFFFF] shadow-sm"
                        : "text-[#B7D4C1] hover:bg-[#2D6A4F]/40 hover:text-[#FFFFFF]"
                    }`}
                  >
                    <Icon className="h-4 w-4 shrink-0" />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </nav>
          </div>

          <div className="space-y-3">
            <div className="relative overflow-hidden rounded-xl border border-white/15">
              <img
                src="/images/hero-farm.jpg"
                alt="CropHive Farmland"
                className="h-28 w-full object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-[#0D2A1D]/90 via-[#0D2A1D]/30 to-transparent p-3 flex flex-col justify-end">
                <div className="text-xs font-semibold text-white">
                  {t.appTitle}
                </div>
                <div className="text-[10px] text-[#B7D4C1]">
                  {t.integrations}:{" "}
                  {healthQuery.data
                    ? `${healthQuery.data.integration_mode === "SIMULATED" ? t.simulated : healthQuery.data.integration_mode}`
                    : t.checking}
                </div>
              </div>
            </div>
          </div>
        </aside>

        {/* Main Content Column */}
        <div className="flex min-w-0 flex-1 flex-col">
          {/* Frosted Glass Top Bar */}
          <header className="glass-header sticky top-0 z-40">
            <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3.5 sm:px-6">
              <div className="flex items-center gap-3">
                <button
                  type="button"
                  onClick={() => setMobileNavOpen(!mobileNavOpen)}
                  className="rounded-lg bg-[#133C29] p-2 text-[#FFFFFF] lg:hidden"
                  aria-label="Toggle Menu"
                >
                  {mobileNavOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
                </button>
                <div>
                  <h1 className="text-base font-bold text-[#133C29] sm:text-lg">
                    {visibleNav.find((n) => n.id === tab)?.label ?? t.signIn}
                  </h1>
                  <p className="hidden text-xs text-[#2D6A4F] sm:block">
                    {t.appSubtitle}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2.5">
                {healthQuery.isLoading && (
                  <span className="hidden items-center gap-1 rounded-full bg-[#FFFFFF]/70 px-3 py-1 text-xs text-[#2D6A4F] sm:inline-flex">
                    <Loader2 className="h-3 w-3 animate-spin" /> {t.checking}
                  </span>
                )}
                {healthQuery.isError && (
                  <span className="hidden items-center gap-1 rounded-full bg-red-100 px-3 py-1 text-xs text-red-800 sm:inline-flex">
                    <AlertCircle className="h-3 w-3" /> Offline
                  </span>
                )}
                {healthQuery.data && (
                  <span className="hidden items-center gap-1 rounded-full border border-white/60 bg-[#FFFFFF]/70 px-3 py-1 text-xs font-semibold text-[#133C29] sm:inline-flex">
                    <ShieldCheck className="h-3.5 w-3.5 text-[#2D6A4F]" />
                    {healthQuery.data.status.toUpperCase()} ({t.connected})
                  </span>
                )}

                <select
                  aria-label="Language"
                  value={lang}
                  onChange={(e) => setLang(e.target.value as SupportedLang)}
                  className="rounded-lg border border-[#C3D6C9] bg-[#FFFFFF]/85 px-2.5 py-1.5 text-xs font-semibold text-[#133C29]"
                >
                  <option value="en">EN</option>
                  <option value="ta">தமிழ்</option>
                  <option value="hi">हिन्दी</option>
                </select>

                <button
                  type="button"
                  onClick={() => selectTab("account")}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[#133C29] px-3 py-1.5 text-xs font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F]"
                >
                  <UserIcon className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">
                    {user ? `${user.username} (${user.role})` : t.signIn}
                  </span>
                </button>
                {user && (
                  <button
                    type="button"
                    onClick={logout}
                    title={t.signOut}
                    className="inline-flex items-center rounded-lg border border-[#C3D6C9] bg-[#FFFFFF]/80 p-1.5 text-[#133C29] hover:bg-[#DCECE1]"
                  >
                    <LogOut className="h-3.5 w-3.5" />
                  </button>
                )}
              </div>
            </div>

            {/* Mobile Drawer Nav */}
            {mobileNavOpen && (
              <div className="border-t border-white/40 bg-[#133C29] px-4 py-3 text-[#FFFFFF] lg:hidden">
                <div className="grid grid-cols-2 gap-2">
                  {visibleNav.map((item) => {
                    const Icon = item.icon;
                    return (
                      <button
                        key={item.id}
                        type="button"
                        onClick={() => selectTab(item.id)}
                        className={`flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium ${
                          tab === item.id ? "bg-[#2D6A4F] text-[#FFFFFF]" : "text-[#B7D4C1]"
                        }`}
                      >
                        <Icon className="h-3.5 w-3.5" />
                        <span>{item.label}</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            )}
          </header>

          {/* Workspace Body */}
          <main className="mx-auto w-full max-w-6xl flex-1 space-y-6 px-4 py-6 sm:px-6">
            {/* Live Database-Backed Bento KPI Strip */}
            <section className="grid grid-cols-2 gap-3 lg:grid-cols-4">
              <div className="glass-panel rounded-2xl p-4">
                <div className="flex items-center justify-between text-xs font-medium text-[#2D6A4F]">
                  <span>{t.kpiActiveListings}</span>
                  <Store className="h-4 w-4 text-[#2D6A4F]" />
                </div>
                <div className="mt-2 text-2xl font-bold text-[#133C29]">
                  {listingsCountQuery.data?.count ?? "—"}
                </div>
              </div>
              <div className="glass-panel rounded-2xl p-4">
                <div className="flex items-center justify-between text-xs font-medium text-[#2D6A4F]">
                  <span>{t.kpiTrackedCrops}</span>
                  <Sprout className="h-4 w-4 text-[#2D6A4F]" />
                </div>
                <div className="mt-2 text-2xl font-bold text-[#133C29]">
                  {cropsCountQuery.data?.count ?? "—"}
                </div>
              </div>
              <div className="glass-panel rounded-2xl p-4">
                <div className="flex items-center justify-between text-xs font-medium text-[#2D6A4F]">
                  <span>{t.kpiColdHubs}</span>
                  <Warehouse className="h-4 w-4 text-[#2D6A4F]" />
                </div>
                <div className="mt-2 text-2xl font-bold text-[#133C29]">
                  {storageCountQuery.data?.count ?? "—"}
                </div>
              </div>
              <div className="glass-panel rounded-2xl p-4">
                <div className="flex items-center justify-between text-xs font-medium text-[#2D6A4F]">
                  <span>{t.kpiYourOrders}</span>
                  <PackageCheck className="h-4 w-4 text-[#2D6A4F]" />
                </div>
                <div className="mt-2 text-2xl font-bold text-[#133C29]">
                  {user ? ordersCountQuery.data?.count ?? "0" : "—"}
                </div>
              </div>
            </section>

            {tab === "marketplace" && <MarketplacePage />}
            {tab === "pricing" && <PricingAdvisorPage />}
            {tab === "forecasts" && <ForecastingPage />}
            {tab === "aggregations" && user && <AggregationsPage />}
            {tab === "logistics" && user && <LogisticsPage />}
            {tab === "services" && <ServicesPage />}
            {tab === "listings" && user?.role === "FARMER" && <FarmerListingsPage />}
            {tab === "verify" && user?.role === "FPO_MANAGER" && <FpoVerificationPage />}
            {tab === "orders" && user && <OrdersPage />}
            {tab === "account" &&
              (authLoading ? (
                <div className="py-12 text-center text-sm text-[#133C29]">
                  {t.loadingSession}
                </div>
              ) : !user ? (
                <AuthPage />
              ) : (
                <section className="glass-panel rounded-2xl p-6">
                  <h2 className="text-base font-bold text-[#133C29]">
                    {t.accountHeading}: {user.username}
                  </h2>
                  <p className="mt-1 text-sm text-[#2D6A4F]">
                    {t.roleLabel}: {user.role} | {t.languageLabel}: {user.preferred_language} |{" "}
                    {t.verifiedLabel}: {user.is_verified ? t.yes : t.pendingStatus}
                  </p>
                </section>
              ))}
          </main>

          {/* Footer (inspired by reference layout) */}
          <footer className="mt-8 bg-[#133C29] text-[#B7D4C1]">
            <div className="mx-auto flex max-w-6xl flex-col justify-between gap-6 px-6 py-6 sm:flex-row sm:items-center">
              <div>
                <div className="flex items-center gap-2 font-bold text-[#FFFFFF]">
                  <Sprout className="h-4 w-4 text-[#EAF2EC]" />
                  <span>{t.appTitle}</span>
                </div>
                <p className="mt-1 text-xs">{t.footerTagline}</p>
              </div>
              <div className="flex flex-wrap gap-4 text-xs">
                <button type="button" onClick={() => selectTab("marketplace")} className="hover:text-[#FFFFFF]">
                  {t.marketplace}
                </button>
                <button type="button" onClick={() => selectTab("pricing")} className="hover:text-[#FFFFFF]">
                  {t.priceAdvisor}
                </button>
                <button type="button" onClick={() => selectTab("forecasts")} className="hover:text-[#FFFFFF]">
                  {t.forecasts}
                </button>
                <button type="button" onClick={() => selectTab("services")} className="hover:text-[#FFFFFF]">
                  {t.services}
                </button>
              </div>
            </div>
          </footer>
        </div>
      </div>
    </div>
  );
}

export function App() {
  return (
    <LanguageProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="*" element={<HomeWorkspace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </LanguageProvider>
  );
}

export default App;
