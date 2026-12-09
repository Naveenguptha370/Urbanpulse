import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import { PlusCircle } from "lucide-react";
import { Badge, Button, DataTable, Input, Select, type ColumnDef } from "@/components/ui";
import { api } from "@/services/api";
import type { ComplaintItem, PaginatedComplaints } from "@/types/complaint";

export function CitizenComplaintsPage() {
  const navigate = useNavigate();
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState("");
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["my-complaints", page, statusFilter, search],
    queryFn: async () =>
      (
        await api.get<PaginatedComplaints>("/complaints", {
          params: {
            page,
            page_size: 10,
            status: statusFilter || undefined,
            search: search || undefined,
          },
        })
      ).data,
  });

  const columns: ColumnDef<ComplaintItem>[] = [
    {
      key: "complaint_code",
      header: "Tracking ID",
      render: (row) => <span className="font-mono text-xs font-semibold text-primary">{row.complaint_code}</span>,
    },
    {
      key: "title",
      header: "Issue",
      render: (row) => (
        <div>
          <p className="font-medium text-ink">{row.title}</p>
          <p className="text-xs text-ink-secondary">{row.category_name}</p>
        </div>
      ),
    },
    {
      key: "priority",
      header: "Priority",
      render: (row) => (
        <Badge
          variant={
            row.priority === "critical" || row.priority === "high"
              ? "danger"
              : row.priority === "medium"
                ? "warning"
                : "neutral"
          }
          className="capitalize"
        >
          {row.priority}
        </Badge>
      ),
    },
    {
      key: "status",
      header: "Status",
      render: (row) => (
        <Badge variant={row.status === "resolved" || row.status === "closed" ? "success" : "default"} className="capitalize">
          {row.status.replace("_", " ")}
        </Badge>
      ),
    },
    {
      key: "created_at",
      header: "Submitted",
      render: (row) => (
        <span className="text-xs text-ink-secondary tabular-nums">
          {new Date(row.created_at).toLocaleDateString()}
        </span>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-ink">My Complaints</h1>
        <Link to="/portal/complaints/new">
          <Button size="sm">
            <PlusCircle className="h-4 w-4" />
            New Complaint
          </Button>
        </Link>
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
        onRowClick={(row) => navigate(`/portal/complaints/${row.id}`)}
        toolbar={
          <div className="flex flex-wrap items-center gap-3 w-full">
            <Input
              placeholder="Search by title or tracking ID..."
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
            </Select>
          </div>
        }
      />
    </div>
  );
}
