import { describe, expect, it } from "vitest";
import { formatShortDate } from "./formatDate";

describe("formatShortDate", () => {
  it("formats an ISO timestamp using locale date string", () => {
    const iso = "2026-12-11T10:30:00.000Z";
    expect(formatShortDate(iso)).toBe(new Date(iso).toLocaleDateString());
  });
});
