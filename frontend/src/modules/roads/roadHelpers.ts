export function roadRepairPriorityLabel(severity: string): string {
  return severity === "critical" ? "Immediate Dispatch" : "Standard Queue";
}
