import { describe, expect, it } from "vitest";
import { isCriticalWaterIssue } from "./waterHelpers";

describe("waterHelpers", () => {
  it("identifies high and critical severity", () => {
    expect(isCriticalWaterIssue("critical")).toBe(true);
    expect(isCriticalWaterIssue("low")).toBe(false);
  });
});
