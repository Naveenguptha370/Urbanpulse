import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { List, Map as MapIcon, ZoomIn, ZoomOut } from "lucide-react";
import { Badge, Button, Card, CardContent, CardHeader, CardTitle, Select } from "@/components/ui";
import { api } from "@/services/api";

interface CityZone {
  id: number;
  code: string;
  name: string;
  center_lat: number;
  center_lng: number;
  svg_path?: string | null;
  color_hex: string;
}

interface MapMarker {
  id: string;
  layer: string;
  code: string;
  title: string;
  priority: string;
  status: string;
  latitude: number;
  longitude: number;
  address_line: string;
  zone_id?: number | null;
}

function projectToSvg(lat: number, lng: number) {
  // Self-contained local city bounding box projection onto 500x450 SVG canvas
  const x = Math.min(470, Math.max(30, ((lng - 77.53) / 0.12) * 440 + 30));
  const y = Math.min(420, Math.max(30, (1 - (lat - 12.91) / 0.1) * 390 + 30));
  return { x, y };
}

export function CityMapPage() {
  const [layer, setLayer] = useState("");
  const [priority, setPriority] = useState("");
  const [viewMode, setViewMode] = useState<"map" | "list">("map");
  const [zoom, setZoom] = useState(1);
  const [selectedMarker, setSelectedMarker] = useState<MapMarker | null>(null);

  const zonesQuery = useQuery({
    queryKey: ["city-zones"],
    queryFn: async () => (await api.get<CityZone[]>("/locations/zones")).data,
  });

  const markersQuery = useQuery({
    queryKey: ["map-markers", layer, priority],
    queryFn: async () =>
      (
        await api.get<MapMarker[]>("/locations/markers", {
          params: {
            layer: layer || undefined,
            priority: priority || undefined,
          },
        })
      ).data,
  });

  const markers = markersQuery.data ?? [];

  const pinColor = (p: string) =>
    p === "critical"
      ? "#DC2626"
      : p === "high"
        ? "#D97706"
        : p === "medium"
          ? "#6D4AFF"
          : "#16A34A";

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-ink">Geographical City Intelligence</h1>
          <p className="text-sm text-ink-secondary">
            Self-contained municipal zone map with live issue layers and priority markers.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button
            size="sm"
            variant={viewMode === "map" ? "primary" : "outline"}
            onClick={() => setViewMode("map")}
          >
            <MapIcon className="h-4 w-4" />
            Map View
          </Button>
          <Button
            size="sm"
            variant={viewMode === "list" ? "primary" : "outline"}
            onClick={() => setViewMode("list")}
          >
            <List className="h-4 w-4" />
            List View
          </Button>
        </div>
      </div>

      <Card>
        <CardContent className="p-4 flex flex-wrap items-center gap-3">
          <Select value={layer} onChange={(e) => setLayer(e.target.value)}>
            <option value="">All Layers</option>
            <option value="complaints">Civic Complaints</option>
            <option value="water">Water Issues</option>
            <option value="roads">Road Damage</option>
          </Select>
          <Select value={priority} onChange={(e) => setPriority(e.target.value)}>
            <option value="">All Priorities</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </Select>
          <div className="ml-auto flex items-center gap-2 text-xs text-ink-secondary">
            <span>{markers.length} markers visible</span>
            {viewMode === "map" && (
              <>
                <Button size="icon" variant="outline" onClick={() => setZoom((z) => Math.max(0.8, z - 0.2))}>
                  <ZoomOut className="h-4 w-4" />
                </Button>
                <Button size="icon" variant="outline" onClick={() => setZoom((z) => Math.min(2, z + 0.2))}>
                  <ZoomIn className="h-4 w-4" />
                </Button>
              </>
            )}
          </div>
        </CardContent>
      </Card>

      {viewMode === "map" ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <Card className="lg:col-span-2 overflow-hidden">
            <CardContent className="p-4 bg-canvas/50 flex items-center justify-center">
              <svg
                viewBox="0 0 500 450"
                className="w-full max-h-[480px] rounded-xl bg-surface border border-violet-border"
                style={{ transform: `scale(${zoom})`, transformOrigin: "center" }}
              >
                {zonesQuery.data?.map((zone) => {
                  const pt = projectToSvg(zone.center_lat, zone.center_lng);
                  return (
                    <g key={zone.id}>
                      {zone.svg_path && (
                        <path
                          d={zone.svg_path}
                          fill={zone.color_hex}
                          stroke="#8B7EC8"
                          strokeWidth="1.5"
                          opacity={0.85}
                        />
                      )}
                      <text
                        x={pt.x}
                        y={pt.y}
                        textAnchor="middle"
                        className="fill-ink-secondary text-[10px] font-semibold pointer-events-none"
                      >
                        {zone.name}
                      </text>
                    </g>
                  );
                })}

                {markers.map((m) => {
                  const pt = projectToSvg(m.latitude, m.longitude);
                  const active = selectedMarker?.id === m.id;
                  return (
                    <g
                      key={m.id}
                      className="cursor-pointer"
                      onClick={() => setSelectedMarker(m)}
                    >
                      <circle
                        cx={pt.x}
                        cy={pt.y}
                        r={active ? 9 : 6.5}
                        fill={pinColor(m.priority)}
                        stroke="#FFFFFF"
                        strokeWidth="2"
                      />
                    </g>
                  );
                })}
              </svg>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Location Inspector</CardTitle>
            </CardHeader>
            <CardContent>
              {selectedMarker ? (
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-xs font-semibold text-primary">
                      {selectedMarker.code}
                    </span>
                    <Badge variant="default" className="capitalize">
                      {selectedMarker.layer}
                    </Badge>
                  </div>
                  <h4 className="font-semibold text-ink">{selectedMarker.title}</h4>
                  <p className="text-xs text-ink-secondary">{selectedMarker.address_line}</p>
                  <div className="flex gap-2 pt-2">
                    <Badge variant="warning" className="capitalize">{selectedMarker.priority}</Badge>
                    <Badge variant="neutral" className="capitalize">{selectedMarker.status.replace("_", " ")}</Badge>
                  </div>
                  <p className="text-[11px] text-ink-muted tabular-nums">
                    Coords: {selectedMarker.latitude.toFixed(4)}, {selectedMarker.longitude.toFixed(4)}
                  </p>
                </div>
              ) : (
                <p className="text-sm text-ink-secondary">
                  Click any marker on the city map to inspect issue details, priority, and coordinates.
                </p>
              )}
            </CardContent>
          </Card>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {markers.map((m) => (
            <Card key={m.id}>
              <CardContent className="p-4 flex items-start justify-between gap-3">
                <div>
                  <p className="font-mono text-xs font-semibold text-primary">{m.code}</p>
                  <p className="font-medium text-ink">{m.title}</p>
                  <p className="text-xs text-ink-secondary mt-0.5">{m.address_line}</p>
                </div>
                <Badge variant="default" className="capitalize shrink-0">{m.layer}</Badge>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
