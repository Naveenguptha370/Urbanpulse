import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Badge, Button } from "./index";

describe("UI Primitives", () => {
  it("renders Button and Badge variants", () => {
    render(
      <div>
        <Button>Submit</Button>
        <Badge variant="success">Resolved</Badge>
      </div>
    );
    expect(screen.getByRole("button", { name: "Submit" })).toBeInTheDocument();
    expect(screen.getByText("Resolved")).toBeInTheDocument();
  });
});
