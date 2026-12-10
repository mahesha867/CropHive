import { describe, expect, it } from "vitest";
import { API_BASE_URL } from "./api";

describe("API configuration", () => {
  it("uses a valid default v1 API base URL", () => {
    expect(API_BASE_URL).toContain("/api/v1");
  });
});
