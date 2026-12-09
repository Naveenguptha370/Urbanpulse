export function isCriticalWaterIssue(severity: string): boolean {
  return severity === "critical" || severity === "high";
}
