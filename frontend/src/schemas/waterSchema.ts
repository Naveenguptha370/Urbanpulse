import { z } from "zod";

export const waterIssueSchema = z.object({
  title: z.string().min(4),
  address_line: z.string().min(3),
  issue_type: z.string().min(2),
  severity: z.enum(["low", "medium", "high", "critical"]),
  description: z.string().min(5),
});
