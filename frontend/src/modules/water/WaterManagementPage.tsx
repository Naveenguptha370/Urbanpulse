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

interface WaterIssue {
  id: number;
  issue_code: string;
  zone_name?: string | null;
  address_line?: string | null;
  issue_type: string;
  severity: string;
  title: string;
  status: string;
}

export function WaterManagementPage() {
  const { notify } = useToast();
  const queryClient = useQueryClient();
  const [modalOpen, setModalOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [address, setAddress] = useState("");
  const [issueType, setIssueType] = useState("Pipeline Leak");
  const [severity, setSeverity] = useState("medium");
  const [description, setDescription] = useState("");

  const statsQuery = useQuery({
    queryKey: ["water-stats"],
    queryFn: async () =>
      (await api.get<{ total_issues: number; resolved_issues: number; active_issues: number }>("/water/stats")).data,
  });

  const issuesQuery = useQuery({
    queryKey: ["water-issues"],
    queryFn: async () => (await api.get<WaterIssue[]>("/water/issues")).data,
  });

  const createMutation = useMutation({
    mutationFn: async () =>
      (
        await api.post("/water/issues", {
          title,
          address_line: address,
          issue_type: issueType,
          severity,
          description,
        })
      ).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["water-issues"] });
      queryClient.invalidateQueries({ queryKey: ["water-stats"] });
      notify("Water issue logged", "Added to Water Supply queue.", "success");
      setModalOpen(false);
      setTitle("");
      setAddress("");
      setDescription("");
    },
    onError: (err) => notify("Error", err.message, "error"),
  });

  const resolveMutation = useMutation({
    mutationFn: async (id: number) =>
      (await api.patch(`/water/issues/${id}`, { status: "resolved" })).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["water-issues"] });
      queryClient.invalidateQueries({ queryKey: ["water-stats"] });
      notify("Issue resolved", "Water issue marked resolved.", "success");
    },
  });

  const columns: ColumnDef<WaterIssue>[] = [
    { key: "code", header: "Code", render: (r) => <span className="font-mono text-xs font-semibold text-primary">{r.issue_code}</span> },
    {
      key: "title",
      header: "Issue",
      render: (r) => (
        <div>
          <p className="font-medium text-ink">{r.title}</p>
          <p className="text-xs text-ink-secondary">{r.issue_type} • {r.address_line ?? "City Zone"}</p>
        </div>
      ),
    },
    { key: "severity", header: "Severity", render: (r) => <Badge variant={r.severity === "high" || r.severity === "critical" ? "danger" : "warning"} className="capitalize">{r.severity}</Badge> },
    { key: "status", header: "Status", render: (r) => <Badge variant={r.status === "resolved" ? "success" : "default"} className="capitalize">{r.status}</Badge> },
    {
      key: "actions",
      header: "Actions",
      render: (r) =>
        r.status !== "resolved" ? (
          <Button size="sm" variant="outline" onClick={() => resolveMutation.mutate(r.id)}>
            Mark Resolved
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
          <h1 className="text-xl font-bold text-ink">Water Management</h1>
          <p className="text-sm text-ink-secondary">Pipeline leakages, supply issues, and maintenance scheduling.</p>
        </div>
        <Button onClick={() => setModalOpen(true)}>
          <Plus className="h-4 w-4" />
          Report Water Issue
        </Button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card><CardContent><p className="text-xs text-ink-secondary">Total Water Issues</p><p className="text-2xl font-bold text-ink mt-1 tabular-nums">{statsQuery.data?.total_issues ?? 0}</p></CardContent></Card>
        <Card><CardContent><p className="text-xs text-ink-secondary">Active Issues</p><p className="text-2xl font-bold text-amber-600 mt-1 tabular-nums">{statsQuery.data?.active_issues ?? 0}</p></CardContent></Card>
        <Card><CardContent><p className="text-xs text-ink-secondary">Resolved</p><p className="text-2xl font-bold text-emerald-600 mt-1 tabular-nums">{statsQuery.data?.resolved_issues ?? 0}</p></CardContent></Card>
      </div>

      <DataTable data={issuesQuery.data ?? []} columns={columns} keyExtractor={(r) => r.id} isLoading={issuesQuery.isLoading} />

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title="Report Water Issue"
        footer={
          <>
            <Button variant="outline" onClick={() => setModalOpen(false)}>Cancel</Button>
            <Button onClick={() => createMutation.mutate()} isLoading={createMutation.isPending}>Submit</Button>
          </>
        }
      >
        <div className="space-y-3">
          <div><Label>Title</Label><Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Main valve leak" /></div>
          <div><Label>Address</Label><Input value={address} onChange={(e) => setAddress(e.target.value)} placeholder="14 Lake View Rd" /></div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <Label>Type</Label>
              <Select value={issueType} onChange={(e) => setIssueType(e.target.value)}>
                <option value="Pipeline Leak">Pipeline Leak</option>
                <option value="Low Pressure">Low Pressure</option>
                <option value="Contamination">Contamination</option>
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
