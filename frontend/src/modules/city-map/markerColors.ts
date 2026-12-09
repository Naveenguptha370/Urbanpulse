export function getMarkerColor(priority: string): string {
  if (priority === "critical") return "#DC2626";
  if (priority === "high") return "#D97706";
  if (priority === "medium") return "#6D4AFF";
  return "#16A34A";
}
