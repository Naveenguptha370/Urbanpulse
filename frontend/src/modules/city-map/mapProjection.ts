export function projectLatLng(lat: number, lng: number) {
  const x = Math.min(470, Math.max(30, ((lng - 77.53) / 0.12) * 440 + 30));
  const y = Math.min(420, Math.max(30, (1 - (lat - 12.91) / 0.1) * 390 + 30));
  return { x, y };
}
