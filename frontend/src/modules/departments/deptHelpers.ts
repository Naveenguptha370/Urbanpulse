export function computeResolutionRate(resolved: number, total: number): number {
  if (total <= 0) return 0;
  return Math.round((resolved / total) * 1000) / 10;
}
