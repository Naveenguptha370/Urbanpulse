import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Badge, Button, DataTable, Input, Label, Modal, Select, Textarea, useToast, type ColumnDef } from "@/components/ui";
import { api } from "@/services/api";
import type { ComplaintItem, PaginatedComplaints } from "@/types/complaint";

export function MunicipalComplaintsPage() {
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("");
  const [search, setSearch] = useState("");
  const [sortBy, setSortBy] = useState("created_at");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

  const [selected, setSelected] = useState<ComplaintItem | null>(null);
  const [nextStatus, setNextStatus] = useState("under_review");
  const [notes, setNotes] = useState("");
  const [reason, setReason] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["municipal-complaints", page, statusFilter, priorityFilter, search, sortBy, sortOrder],
    queryFn: async () =>
      (
        await api.get<PaginatedComplaints>("/complaints", {
          params: {
            page,
            page_size: 10,
            status: statusFilter || undefined,
            priority: priorityFilter || undefined,
            search: search || undefined,
            sort_by: sortBy,
            sort_order: sortOrder,
          },
        })
      ).data,
  });

  const statusMutation = useMutation({
    mutationFn: async () => {
      if (!selected) return;
      return (
        await api.post(`/complaints/${selected.id}/status`, {
          status: nextStatus,
          notes: notes || undefined,
          reason: reason || undefined,
        })
      ).data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["municipal-complaints"] });
      notify("Status updated", "Complaint lifecycle transitioned.", "success");
      setSelected(null);
      setNotes("");
      setReason("");
    },
    onError: (err) => notify("Transition rejected", err.message, "error"),
  });

  const handleSort = (key: string) => {
    if (sortBy === key) {
      setSortOrder((prev) => (prev === "asc" ? "desc" : "asc"));
    } else {
      setSortBy(key);
      setSortOrder("desc");
    }
  };

  const columns: ColumnDef<ComplaintItem>[] = [
    {
      key: "complaint_code",
      header: "Code",
      sortable: true,
      render: (r) => <span className="font-mono text-xs font-semibold text-primary">{r.complaint_code}</span>,
    },
    {
      key: "title",
      header: "Complaint",
      render: (r) => (
        <div>
          <p className="font-medium text-ink">{r.title}</p>
          <p className="text-xs text-ink-secondary">
            {r.category_name} • {r.citizen_name}
          </p>
        </div>
      ),
    },
    {
      key: "priority",
      header: "Priority",
      sortable: true,
      render: (r) => (
        <Badge
          variant={
            r.priority === "critical" || r.priority === "high"
              ? "danger"
              : r.priority === "medium"
                ? "warning"
                : "neutral"
          }
          className="capitalize"
        >
          {r.priority}
        </Badge>
      ),
    },
    {
      key: "status",
      header: "Status",
      sortable: true,
      render: (r) => (
        <Badge variant="default" className="capitalize">
          {r.status.replace("_", " ")}
        </Badge>
      ),
    },
    {
      key: "actions",
      header: "Actions",
      render: (r) => (
        <Button
          size="sm"
          variant="outline"
          onClick={(e) => {
            e.stopPropagation();
            setSelected(r);
          }}
        >
          Update Status
        </Button>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-ink">Complaints Triage & Lifecycle</h1>
        <p className="text-sm text-ink-secondary">
          Review, assign, and transition civic complaints across municipal departments.
        </p>
      </div>

      <DataTable
        data={data?.items ?? []}
        columns={columns}
        keyExtractor={(r) => r.id}
        isLoading={isLoading}
        page={page}
        pageSize={10}
        total={data?.total ?? 0}
        onPageChange={setPage}
        sortBy={sortBy}
        sortOrder={sortOrder}
        onSort={handleSort}
        toolbar={
          <div className="flex flex-wrap items-center gap-3 w-full">
            <Input
              placeholder="Search code or title..."
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              className="max-w-xs"
            />
            <Select
              value={statusFilter}
              onChange={(e) => {
                setStatusFilter(e.target.value);
                setPage(1);
              }}
            >
              <option value="">All statuses</option>
              <option value="submitted">Submitted</option>
              <option value="under_review">Under Review</option>
              <option value="assigned">Assigned</option>
              <option value="in_progress">In Progress</option>
              <option value="resolved">Resolved</option>
              <option value="verified">Verified</option>
              <option value="closed">Closed</option>
              <option value="rejected">Rejected</option>
              <option value="reopened">Reopened</option>
            </Select>
            <Select
              value={priorityFilter}
              onChange={(e) => {
                setPriorityFilter(e.target.value);
                setPage(1);
              }}
            >
              <option value="">All priorities</option>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </Select>
          </div>
        }
      />

      <Modal
        open={Boolean(selected)}
        onClose={() => setSelected(null)}
        title={`Update Status — ${selected?.complaint_code ?? ""}`}
        description={selected?.title}
        footer={
          <>
            <Button variant="outline" onClick={() => setSelected(null)}>
              Cancel
            </Button>
            <Button onClick={() => statusMutation.mutate()} isLoading={statusMutation.isPending}>
              Apply Transition
            </Button>
          </>
        }
      >
        <div className="space-y-4">
          <div>
            <Label htmlFor="next_status">Target Status</Label>
            <Select
              id="next_status"
              value={nextStatus}
              onChange={(e) => setNextStatus(e.target.value)}
            >
              <option value="under_review">Under Review</option>
              <option value="assigned">Assigned</option>
              <option value="in_progress">In Progress</option>
              <option value="resolved">Resolved</option>
              <option value="verified">Verified</option>
              <option value="closed">Closed</option>
              <option value="rejected">Rejected</option>
              <option value="reopened">Reopened</option>
            </Select>
          </div>
          {(nextStatus === "rejected" || nextStatus === "reopened") && (
            <div>
              <Label htmlFor="reason">Reason (required)</Label>
              <Textarea
                id="reason"
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                placeholder="Provide clear justification..."
              />
            </div>
          )}
          <div>
            <Label htmlFor="notes">Resolution / Triage Notes</Label>
            <Textarea
              id="notes"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Optional notes recorded in status history..."
            />
          </div>
        </div>
      </Modal>
    </div>
  );
}
