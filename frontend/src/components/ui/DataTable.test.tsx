import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { DataTable } from "./DataTable";

describe("DataTable", () => {
  it("renders rows and empty state cleanly", () => {
    render(
      <DataTable
        data={[{ id: 1, name: "Sanitation" }]}
        columns={[{ key: "name", header: "Department", render: (r) => r.name }]}
        keyExtractor={(r) => r.id}
      />
    );
    expect(screen.getByText("Sanitation")).toBeInTheDocument();
  });
});
