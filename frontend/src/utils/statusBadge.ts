export function getStatusVariant(status: string) {
  if (["resolved", "verified", "closed"].includes(status)) return "success" as const;
  if (status === "rejected") return "danger" as const;
  if (status === "in_progress" || status === "reopened") return "warning" as const;
  return "default" as const;
}
