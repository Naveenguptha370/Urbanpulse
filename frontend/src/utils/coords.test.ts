import { describe, expect, it } from "vitest";
import { formatCoords } from "./coords";

describe("formatCoords", () => {
  it("formats latitude and longitude to four decimal places", () => {
    expect(formatCoords(17.385044, 78.486671)).toBe("17.3850, 78.4867");
    expect(formatCoords(-33.8688, 151.2093)).toBe("-33.8688, 151.2093");
  });
});
