import { describe, expect, it } from "vitest";
import { inspectionSchema } from "./inspectionSchema";
import { roadIssueSchema } from "./roadSchema";
import { fieldTaskSchema } from "./taskSchema";
import { waterIssueSchema } from "./waterSchema";

describe("validation schemas", () => {
  it("validates roadIssueSchema and waterIssueSchema payloads", () => {
    const validPayload = {
      title: "Main Street Repair",
      address_line: "120 Elm Ave",
      issue_type: "pothole",
      severity: "high" as const,
      description: "Large pothole near intersection",
    };

    expect(roadIssueSchema.safeParse(validPayload).success).toBe(true);
    expect(waterIssueSchema.safeParse(validPayload).success).toBe(true);

    expect(
      roadIssueSchema.safeParse({ ...validPayload, title: "Bad", severity: "urgent" }).success,
    ).toBe(false);
    expect(
      waterIssueSchema.safeParse({ ...validPayload, description: "abc" }).success,
    ).toBe(false);
  });

  it("validates fieldTaskSchema coercion and inspectionSchema optional recommendation", () => {
    const validTask = fieldTaskSchema.safeParse({
      department_id: "3",
      title: "Inspect valve",
      priority: "medium",
    });
    expect(validTask.success).toBe(true);
    if (validTask.success) {
      expect(validTask.data.department_id).toBe(3);
    }

    expect(
      fieldTaskSchema.safeParse({ department_id: 0, title: "Inspect valve", priority: "low" })
        .success,
    ).toBe(false);

    expect(inspectionSchema.safeParse({ findings: "Pipeline intact" }).success).toBe(true);
    expect(
      inspectionSchema.safeParse({ findings: "Good", recommendation: "Monitor" }).success,
    ).toBe(false);
  });
});
