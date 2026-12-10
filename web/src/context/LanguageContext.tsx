import { createContext, useContext, useState, ReactNode } from "react";
import { SupportedLang, TRANSLATIONS } from "../i18n/translations";

interface LanguageContextValue {
  lang: SupportedLang;
  setLang: (lang: SupportedLang) => void;
  t: (typeof TRANSLATIONS)[SupportedLang];
}

const LanguageContext = createContext<LanguageContextValue | null>(null);

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<SupportedLang>(() => {
    const saved = localStorage.getItem("crophive_lang");
    return saved === "ta" || saved === "hi" ? saved : "en";
  });

  const setLang = (next: SupportedLang) => {
    localStorage.setItem("crophive_lang", next);
    setLangState(next);
  };

  return (
    <LanguageContext.Provider
      value={{ lang, setLang, t: TRANSLATIONS[lang] }}
    >
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  if (!ctx) throw new Error("useLanguage must be used inside LanguageProvider");
  return ctx;
}
