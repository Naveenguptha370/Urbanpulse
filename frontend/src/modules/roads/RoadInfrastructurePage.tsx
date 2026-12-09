import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import {
  Badge,
  Button,
  Card,
  CardContent,
  DataTable,
  Input,
  Label,
  Modal,
  Select,
  Textarea,
  useToast,
  type ColumnDef,
} from "@/components/ui";
import { api } from "@/services/api";

interface RoadIssue {
  id: number;
  issue_code: string;
  address_line?: string | null;
  issue_type: string;
  severity: string;
  title: string;
  status: string;
}

export function RoadInfrastructurePage() {
  const { notify } = useToast();
  const queryClient = useQueryClient();
  const [modalOpen, setModalOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [address, setAddress] = useState("");
  const [issueType, setIssueType] = useState("Pothole");
  const [severity, setSeverity] = useState("high");
  const [description, setDescription] = useState("");

  const statsQuery = useQuery({
    queryKey: ["road-stats"],
    queryFn: async () =>
      (await api.get<{ total_issues: number; repaired_issues: number; open_issues: number }>("/roads/stats")).data,
  });

  const issuesQuery = useQuery({
    queryKey: ["road-issues"],
    queryFn: async () => (await api.get<RoadIssue[]>("/roads/issues")).data,
  });

  const createMutation = useMutation({
    mutationFn: async () =>
      (
        await api.post("/roads/issues", {
          title,
          address_line: address,
          issue_type: issueType,
          severity,
          description,
        })
      ).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["road-issues"] });
      queryClient.invalidateQueries({ queryKey: ["road-stats"] });
      notify("Road issue logged", "Added to Road Maintenance queue.", "success");
      setModalOpen(false);
      setTitle("");
      setAddress("");
      setDescription("");
    },
    onError: (err) => notify("Error", err.message, "error"),
  });

  const repairMutation = useMutation({
    mutationFn: async (id: number) =>
      (await api.patch(`/roads/issues/${id}`, { status: "repaired" })).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["road-issues"] });
      queryClient.invalidateQueries({ queryKey: ["road-stats"] });
      notify("Road repaired", "Marked as repaired.", "success");
    },
  });

  const columns: ColumnDef<RoadIssue>[] = [
    { key: "code", header: "Code", render: (r) => <span className="font-mono text-xs font-semibold text-primary">{r.issue_code}</span> },
    {
      key: "title",
      header: "Road Damage / Pothole",
      render: (r) => (
        <div>
          <p className="font-medium text-ink">{r.title}</p>
          <p className="text-xs text-ink-secondary">{r.issue_type} • {r.address_line ?? "City Zone"}</p>
        </div>
      ),
    },
    { key: "severity", header: "Severity", render: (r) => <Badge variant={r.severity === "high" || r.severity === "critical" ? "danger" : "warning"} className="capitalize">{r.severity}</Badge> },
    { key: "status", header: "Status", render: (r) => <Badge variant={r.status === "repaired" ? "success" : "default"} className="capitalize">{r.status}</Badge> },
    {
      key: "actions",
      header: "Actions",
      render: (r) =>
        r.status !== "repaired" ? (
          <Button size="sm" variant="outline" onClick={() => repairMutation.mutate(r.id)}>
            Mark Repaired
          </Button>
        ) : (
          <span className="text-xs text-ink-muted">Completed</span>
        ),
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-ink">Road Infrastructure</h1>
          <p className="text-sm text-ink-secondary">Pothole tracking, inspections, and road repair maintenance.</p>
        </div>
        <Button onClick={() => setModalOpen(true)}>
          <Plus className="h-4 w-4" />
          Report Road Damage
        </Button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card><CardContent><p className="text-xs text-ink-secondary">Total Road Issues</p><p className="text-2xl font-bold text-ink mt-1 tabular-nums">{statsQuery.data?.total_issues ?? 0}</p></CardContent></Card>
        <Card><CardContent><p className="text-xs text-ink-secondary">Open Repairs</p><p className="text-2xl font-bold text-amber-600 mt-1 tabular-nums">{statsQuery.data?.open_issues ?? 0}</p></CardContent></Card>
        <Card><CardContent><p className="text-xs text-ink-secondary">Repaired</p><p className="text-2xl font-bold text-emerald-600 mt-1 tabular-nums">{statsQuery.data?.repaired_issues ?? 0}</p></CardContent></Card>
      </div>

      <DataTable data={issuesQuery.data ?? []} columns={columns} keyExtractor={(r) => r.id} isLoading={issuesQuery.isLoading} />

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title="Report Road Damage"
        footer={
          <>
            <Button variant="outline" onClick={() => setModalOpen(false)}>Cancel</Button>
            <Button onClick={() => createMutation.mutate()} isLoading={createMutation.isPending}>Submit</Button>
          </>
        }
      >
        <div className="space-y-3">
          <div><Label>Title</Label><Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Deep pothole on MG Crossroad" /></div>
          <div><Label>Location Address</Label><Input value={address} onChange={(e) => setAddress(e.target.value)} placeholder="MG Crossroad, Sector 2" /></div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <Label>Type</Label>
              <Select value={issueType} onChange={(e) => setIssueType(e.target.value)}>
                <option value="Pothole">Pothole</option>
                <option value="Surface Crack">Surface Crack</option>
                <option value="Cave-in">Cave-in</option>
              </Select>
            </div>
            <div>
              <Label>Severity</Label>
              <Select value={severity} onChange={(e) => setSeverity(e.target.value)}>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </Select>
            </div>
          </div>
          <div><Label>Description</Label><Textarea value={description} onChange={(e) => setDescription(e.target.value)} /></div>
        </div>
      </Modal>
    </div>
  );
}
