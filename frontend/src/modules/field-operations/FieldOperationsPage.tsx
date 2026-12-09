import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ClipboardCheck, Plus } from "lucide-react";
import {
  Badge,
  Button,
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

interface FieldTask {
  id: number;
  task_code: string;
  department_id: number;
  department_name?: string | null;
  officer_name?: string | null;
  title: string;
  priority: string;
  status: string;
  inspections: Array<{ id: number; findings: string }>;
}

interface DepartmentOpt {
  id: number;
  name: string;
}

interface OfficerOpt {
  id: number;
  full_name: string;
}

export function FieldOperationsPage() {
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const [createOpen, setCreateOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [departmentId, setDepartmentId] = useState("");
  const [officerId, setOfficerId] = useState("");
  const [priority, setPriority] = useState("medium");
  const [instructions, setInstructions] = useState("");

  const [inspectTask, setInspectTask] = useState<FieldTask | null>(null);
  const [findings, setFindings] = useState("");
  const [recommendation, setRecommendation] = useState("");

  const tasksQuery = useQuery({
    queryKey: ["field-tasks"],
    queryFn: async () => (await api.get<FieldTask[]>("/tasks")).data,
  });
  const deptsQuery = useQuery({
    queryKey: ["departments"],
    queryFn: async () => (await api.get<DepartmentOpt[]>("/departments")).data,
  });
  const officersQuery = useQuery({
    queryKey: ["officers"],
    queryFn: async () => (await api.get<OfficerOpt[]>("/officers")).data,
  });

  const createTask = useMutation({
    mutationFn: async () =>
      (
        await api.post("/tasks", {
          department_id: Number(departmentId),
          officer_id: officerId ? Number(officerId) : null,
          title,
          priority,
          instructions,
        })
      ).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["field-tasks"] });
      notify("Task scheduled", "Field task assigned.", "success");
      setCreateOpen(false);
      setTitle("");
      setInstructions("");
    },
    onError: (err) => notify("Error", err.message, "error"),
  });

  const completeTask = useMutation({
    mutationFn: async (id: number) =>
      (await api.patch(`/tasks/${id}`, { status: "completed" })).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["field-tasks"] });
      notify("Task completed", "Status updated to completed.", "success");
    },
  });

  const submitInspection = useMutation({
    mutationFn: async () => {
      if (!inspectTask) return;
      return (
        await api.post(`/tasks/${inspectTask.id}/inspections`, {
          findings,
          recommendation,
        })
      ).data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["field-tasks"] });
      notify("Inspection logged", "Field report saved.", "success");
      setInspectTask(null);
      setFindings("");
      setRecommendation("");
    },
    onError: (err) => notify("Error", err.message, "error"),
  });

  const columns: ColumnDef<FieldTask>[] = [
    { key: "code", header: "Code", render: (r) => <span className="font-mono text-xs font-semibold text-primary">{r.task_code}</span> },
    {
      key: "title",
      header: "Task",
      render: (r) => (
        <div>
          <p className="font-medium text-ink">{r.title}</p>
          <p className="text-xs text-ink-secondary">{r.department_name} • {r.officer_name ?? "Unassigned"}</p>
        </div>
      ),
    },
    { key: "priority", header: "Priority", render: (r) => <Badge variant={r.priority === "high" || r.priority === "critical" ? "danger" : "neutral"} className="capitalize">{r.priority}</Badge> },
    { key: "status", header: "Status", render: (r) => <Badge variant={r.status === "completed" ? "success" : "default"} className="capitalize">{r.status.replace("_", " ")}</Badge> },
    { key: "inspections", header: "Reports", render: (r) => <span className="tabular-nums">{r.inspections.length}</span> },
    {
      key: "actions",
      header: "Actions",
      render: (r) => (
        <div className="flex items-center gap-2">
          <Button size="sm" variant="outline" onClick={() => setInspectTask(r)}>
            <ClipboardCheck className="h-3.5 w-3.5" />
            Inspect
          </Button>
          {r.status !== "completed" && (
            <Button size="sm" variant="secondary" onClick={() => completeTask.mutate(r.id)}>
              Complete
            </Button>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-ink">Field Operations</h1>
          <p className="text-sm text-ink-secondary">Task dispatch, scheduling, and field inspection reports.</p>
        </div>
        <Button onClick={() => setCreateOpen(true)}>
          <Plus className="h-4 w-4" />
          Assign Field Task
        </Button>
      </div>

      <DataTable data={tasksQuery.data ?? []} columns={columns} keyExtractor={(r) => r.id} isLoading={tasksQuery.isLoading} />

      <Modal
        open={createOpen}
        onClose={() => setCreateOpen(false)}
        title="Assign Field Task"
        footer={
          <>
            <Button variant="outline" onClick={() => setCreateOpen(false)}>Cancel</Button>
            <Button onClick={() => createTask.mutate()} isLoading={createTask.isPending}>Create Task</Button>
          </>
        }
      >
        <div className="space-y-3">
          <div><Label>Task Title</Label><Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Inspect drainage blockage" /></div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <Label>Department</Label>
              <Select value={departmentId} onChange={(e) => setDepartmentId(e.target.value)}>
                <option value="">Select department...</option>
                {deptsQuery.data?.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
              </Select>
            </div>
            <div>
              <Label>Field Officer</Label>
              <Select value={officerId} onChange={(e) => setOfficerId(e.target.value)}>
                <option value="">Unassigned</option>
                {officersQuery.data?.map((o) => <option key={o.id} value={o.id}>{o.full_name}</option>)}
              </Select>
            </div>
          </div>
          <div>
            <Label>Priority</Label>
            <Select value={priority} onChange={(e) => setPriority(e.target.value)}>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </Select>
          </div>
          <div><Label>Instructions</Label><Textarea value={instructions} onChange={(e) => setInstructions(e.target.value)} /></div>
        </div>
      </Modal>

      <Modal
        open={Boolean(inspectTask)}
        onClose={() => setInspectTask(null)}
        title={`Submit Inspection — ${inspectTask?.task_code ?? ""}`}
        footer={
          <>
            <Button variant="outline" onClick={() => setInspectTask(null)}>Cancel</Button>
            <Button onClick={() => submitInspection.mutate()} isLoading={submitInspection.isPending}>Submit Report</Button>
          </>
        }
      >
        <div className="space-y-3">
          <div><Label>Field Findings</Label><Textarea value={findings} onChange={(e) => setFindings(e.target.value)} placeholder="Describe on-site observations..." /></div>
          <div><Label>Recommendation (optional)</Label><Textarea value={recommendation} onChange={(e) => setRecommendation(e.target.value)} /></div>
        </div>
      </Modal>
    </div>
  );
}
