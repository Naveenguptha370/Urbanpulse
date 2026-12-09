import { describe, expect, it } from "vitest";
import { projectLatLng } from "./mapProjection";
import { getMarkerColor } from "./markerColors";

describe("CityMap helpers", () => {
  it("projects coordinates within SVG bounds and maps marker colors", () => {
    const pt = projectLatLng(12.9716, 77.5946);
    expect(pt.x).toBeGreaterThanOrEqual(30);
    expect(pt.y).toBeGreaterThanOrEqual(30);
    expect(getMarkerColor("critical")).toBe("#DC2626");
  });
});
