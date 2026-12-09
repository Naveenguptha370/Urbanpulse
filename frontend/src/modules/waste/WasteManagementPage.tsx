import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Plus, Truck } from "lucide-react";
import {
  Badge,
  Button,
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  DataTable,
  Input,
  Label,
  Modal,
  Select,
  useToast,
  type ColumnDef,
} from "@/components/ui";
import { api } from "@/services/api";

interface WasteVehicle {
  id: number;
  registration_number: string;
  vehicle_type: string;
  capacity_tons: number;
  driver_name: string;
  zone_name?: string | null;
  status: string;
}

interface WasteCollection {
  id: number;
  zone_name?: string | null;
  vehicle_reg?: string | null;
  waste_category: string;
  scheduled_date: string;
  status: string;
  collected_tons: number;
  missed_reason?: string | null;
}

interface WasteStats {
  total_collections: number;
  completed_collections: number;
  missed_collections: number;
  efficiency_percent: number;
  total_tons_collected: number;
  by_category: Array<{ category: string; count: number; tons: number }>;
}

export function WasteManagementPage() {
  const { notify } = useToast();
  const queryClient = useQueryClient();
  const [modalOpen, setModalOpen] = useState(false);
  const [wasteCategory, setWasteCategory] = useState("Organic");
  const [scheduledDate, setScheduledDate] = useState("2026-12-09");
  const [status, setStatus] = useState("scheduled");
  const [collectedTons, setCollectedTons] = useState("0");

  const statsQuery = useQuery({
    queryKey: ["waste-stats"],
    queryFn: async () => (await api.get<WasteStats>("/waste/stats")).data,
  });
  const collectionsQuery = useQuery({
    queryKey: ["waste-collections"],
    queryFn: async () => (await api.get<WasteCollection[]>("/waste/collections")).data,
  });
  const vehiclesQuery = useQuery({
    queryKey: ["waste-vehicles"],
    queryFn: async () => (await api.get<WasteVehicle[]>("/waste/vehicles")).data,
  });

  const createCollection = useMutation({
    mutationFn: async () =>
      (
        await api.post("/waste/collections", {
          waste_category: wasteCategory,
          scheduled_date: scheduledDate,
          status,
          collected_tons: Number(collectedTons) || 0,
        })
      ).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["waste-collections"] });
      queryClient.invalidateQueries({ queryKey: ["waste-stats"] });
      notify("Schedule added", "Waste collection record saved.", "success");
      setModalOpen(false);
    },
    onError: (err) => notify("Failed", err.message, "error"),
  });

  const collectionCols: ColumnDef<WasteCollection>[] = [
    { key: "scheduled_date", header: "Date", render: (r) => <span className="tabular-nums">{r.scheduled_date}</span> },
    { key: "waste_category", header: "Category", render: (r) => <span className="font-medium">{r.waste_category}</span> },
    { key: "zone", header: "Zone", render: (r) => r.zone_name ?? "City-Wide" },
    { key: "vehicle", header: "Vehicle", render: (r) => r.vehicle_reg ?? "Unassigned" },
    {
      key: "status",
      header: "Status",
      render: (r) => (
        <Badge
          variant={r.status === "completed" ? "success" : r.status === "missed" ? "danger" : "default"}
          className="capitalize"
        >
          {r.status}
        </Badge>
      ),
    },
    { key: "tons", header: "Tons", render: (r) => <span className="tabular-nums">{r.collected_tons}</span> },
  ];

  const vehicleCols: ColumnDef<WasteVehicle>[] = [
    { key: "reg", header: "Registration", render: (r) => <span className="font-mono text-xs font-semibold">{r.registration_number}</span> },
    { key: "type", header: "Type", render: (r) => r.vehicle_type },
    { key: "driver", header: "Driver", render: (r) => r.driver_name },
    { key: "cap", header: "Capacity (t)", render: (r) => r.capacity_tons },
    { key: "status", header: "Status", render: (r) => <Badge variant="success" className="capitalize">{r.status}</Badge> },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-ink">Waste Management</h1>
          <p className="text-sm text-ink-secondary">Collection schedules, fleet vehicles, and area efficiency.</p>
        </div>
        <Button onClick={() => setModalOpen(true)}>
          <Plus className="h-4 w-4" />
          Schedule Collection
        </Button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <Card><CardContent><p className="text-xs text-ink-secondary">Total Schedules</p><p className="text-2xl font-bold text-ink mt-1 tabular-nums">{statsQuery.data?.total_collections ?? 0}</p></CardContent></Card>
        <Card><CardContent><p className="text-xs text-ink-secondary">Completed</p><p className="text-2xl font-bold text-emerald-600 mt-1 tabular-nums">{statsQuery.data?.completed_collections ?? 0}</p></CardContent></Card>
        <Card><CardContent><p className="text-xs text-ink-secondary">Missed Pickups</p><p className="text-2xl font-bold text-red-600 mt-1 tabular-nums">{statsQuery.data?.missed_collections ?? 0}</p></CardContent></Card>
        <Card><CardContent><p className="text-xs text-ink-secondary">Efficiency / Tons</p><p className="text-2xl font-bold text-primary mt-1 tabular-nums">{statsQuery.data?.efficiency_percent ?? 0}% • {statsQuery.data?.total_tons_collected ?? 0}t</p></CardContent></Card>
      </div>

      <Card>
        <CardHeader><CardTitle>Waste Tonnage by Category</CardTitle></CardHeader>
        <CardContent className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={statsQuery.data?.by_category ?? []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E4E0F2" />
              <XAxis dataKey="category" tick={{ fontSize: 12, fill: "#5C5870" }} />
              <YAxis tick={{ fontSize: 12, fill: "#5C5870" }} />
              <Tooltip />
              <Bar dataKey="tons" fill="#6D4AFF" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <DataTable
        data={collectionsQuery.data ?? []}
        columns={collectionCols}
        keyExtractor={(r) => r.id}
        isLoading={collectionsQuery.isLoading}
        toolbar={<span className="text-sm font-semibold text-ink">Collection Schedules & Reports</span>}
      />

      <DataTable
        data={vehiclesQuery.data ?? []}
        columns={vehicleCols}
        keyExtractor={(r) => r.id}
        isLoading={vehiclesQuery.isLoading}
        toolbar={
          <span className="inline-flex items-center gap-2 text-sm font-semibold text-ink">
            <Truck className="h-4 w-4 text-primary" />
            Fleet Vehicles
          </span>
        }
      />

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title="Schedule Waste Collection"
        footer={
          <>
            <Button variant="outline" onClick={() => setModalOpen(false)}>Cancel</Button>
            <Button onClick={() => createCollection.mutate()} isLoading={createCollection.isPending}>Save</Button>
          </>
        }
      >
        <div className="space-y-4">
          <div>
            <Label>Waste Category</Label>
            <Select value={wasteCategory} onChange={(e) => setWasteCategory(e.target.value)}>
              <option value="Organic">Organic</option>
              <option value="Recyclable">Recyclable</option>
              <option value="Hazardous">Hazardous</option>
              <option value="General">General</option>
            </Select>
          </div>
          <div>
            <Label>Scheduled Date</Label>
            <Input type="date" value={scheduledDate} onChange={(e) => setScheduledDate(e.target.value)} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <Label>Status</Label>
              <Select value={status} onChange={(e) => setStatus(e.target.value)}>
                <option value="scheduled">Scheduled</option>
                <option value="completed">Completed</option>
                <option value="missed">Missed</option>
              </Select>
            </div>
            <div>
              <Label>Collected Tons</Label>
              <Input type="number" step="0.1" value={collectedTons} onChange={(e) => setCollectedTons(e.target.value)} />
            </div>
          </div>
        </div>
      </Modal>
    </div>
  );
}
