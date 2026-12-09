import { z } from "zod";

export const inspectionSchema = z.object({
  findings: z.string().min(5),
  recommendation: z.string().optional(),
});
