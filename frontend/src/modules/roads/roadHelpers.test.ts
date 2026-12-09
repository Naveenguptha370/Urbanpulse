import { describe, expect, it } from "vitest";
import { roadRepairPriorityLabel } from "./roadHelpers";

describe("roadHelpers", () => {
  it("labels critical road damage for immediate dispatch", () => {
    expect(roadRepairPriorityLabel("critical")).toBe("Immediate Dispatch");
    expect(roadRepairPriorityLabel("medium")).toBe("Standard Queue");
  });
});
