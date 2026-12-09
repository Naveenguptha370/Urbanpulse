import { describe, expect, it } from "vitest";
import { computeResolutionRate } from "./deptHelpers";

describe("deptHelpers", () => {
  it("computes resolution rate accurately", () => {
    expect(computeResolutionRate(3, 4)).toBe(75);
    expect(computeResolutionRate(0, 0)).toBe(0);
  });
});
