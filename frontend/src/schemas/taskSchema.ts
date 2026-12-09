import { z } from "zod";

export const fieldTaskSchema = z.object({
  department_id: z.coerce.number().min(1),
  title: z.string().min(4),
  priority: z.enum(["low", "medium", "high", "critical"]),
});
