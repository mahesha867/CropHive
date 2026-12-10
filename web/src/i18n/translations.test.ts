import { describe, expect, it } from "vitest";
import { TRANSLATIONS } from "./translations";

describe("Multilingual translation dictionaries", () => {
  it("keeps identical keys and non-empty strings across en, ta, and hi", () => {
    const enKeys = Object.keys(TRANSLATIONS.en).sort();
    const taKeys = Object.keys(TRANSLATIONS.ta).sort();
    const hiKeys = Object.keys(TRANSLATIONS.hi).sort();

    expect(taKeys).toEqual(enKeys);
    expect(hiKeys).toEqual(enKeys);

    for (const key of enKeys) {
      expect(TRANSLATIONS.en[key as keyof typeof TRANSLATIONS.en].length).toBeGreaterThan(0);
      expect(TRANSLATIONS.ta[key as keyof typeof TRANSLATIONS.ta].length).toBeGreaterThan(0);
      expect(TRANSLATIONS.hi[key as keyof typeof TRANSLATIONS.hi].length).toBeGreaterThan(0);
    }
  });
});
