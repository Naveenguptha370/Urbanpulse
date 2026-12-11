import { describe, expect, it } from "vitest";
import { formatTonnage } from "./wasteHelpers";

describe("wasteHelpers", () => {
  it("formats tonnage to one decimal place with metric unit", () => {
    expect(formatTonnage(0)).toBe("0.0 t");
    expect(formatTonnage(12)).toBe("12.0 t");
    expect(formatTonnage(4.567)).toBe("4.6 t");
  });
});
