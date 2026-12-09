export function formatShortDate(iso: string): string {
  return new Date(iso).toLocaleDateString();
}
