import { describe, expect, it } from "vitest";
import { useKeyboardShortcut } from "./useKeyboardShortcut";

describe("useKeyboardShortcut", () => {
  it("exports shortcut hook function", () => {
    expect(typeof useKeyboardShortcut).toBe("function");
  });
});
