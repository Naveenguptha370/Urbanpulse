import { describe, expect, it } from "vitest";
import { getStatusVariant } from "./statusBadge";

describe("getStatusVariant", () => {
  it("maps statuses to semantic badge variants", () => {
    expect(getStatusVariant("resolved")).toBe("success");
    expect(getStatusVariant("rejected")).toBe("danger");
    expect(getStatusVariant("submitted")).toBe("default");
  });
});
