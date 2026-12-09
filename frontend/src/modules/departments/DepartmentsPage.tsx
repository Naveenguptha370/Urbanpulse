import { useQuery } from "@tanstack/react-query";
import { Building2, Clock, Users } from "lucide-react";
import { Badge, Card, CardContent, CardHeader, CardTitle, DataTable, Skeleton, type ColumnDef } from "@/components/ui";
import { api } from "@/services/api";

interface DepartmentItem {
  id: number;
  code: string;
  name: string;
  description?: string | null;
  sla_hours: number;
  is_active: boolean;
  officer_count: number;
  total_complaints: number;
  resolved_complaints: number;
}

interface OfficerItem {
  id: number;
  full_name: string;
  email: string;
  department_name: string;
  badge_number: string;
  specialization?: string | null;
  is_available: boolean;
  active_tasks: number;
}

export function DepartmentsPage() {
  const deptsQuery = useQuery({
    queryKey: ["departments"],
    queryFn: async () => (await api.get<DepartmentItem[]>("/departments")).data,
  });
  const officersQuery = useQuery({
    queryKey: ["officers"],
    queryFn: async () => (await api.get<OfficerItem[]>("/officers")).data,
  });

  const officerCols: ColumnDef<OfficerItem>[] = [
    { key: "badge", header: "Badge", render: (r) => <span className="font-mono text-xs font-semibold text-primary">{r.badge_number}</span> },
    { key: "name", header: "Officer", render: (r) => <div><p className="font-medium text-ink">{r.full_name}</p><p className="text-xs text-ink-secondary">{r.email}</p></div> },
    { key: "dept", header: "Department", render: (r) => r.department_name },
    { key: "spec", header: "Specialization", render: (r) => r.specialization ?? "General Field" },
    { key: "tasks", header: "Active Tasks", render: (r) => <span className="tabular-nums font-medium">{r.active_tasks}</span> },
    { key: "avail", header: "Availability", render: (r) => <Badge variant={r.is_available ? "success" : "warning"}>{r.is_available ? "Available" : "Busy"}</Badge> },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-ink">Department Management</h1>
        <p className="text-sm text-ink-secondary">Municipal departments, SLA targets, and personnel roster.</p>
      </div>

      {deptsQuery.isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-40" />)}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {deptsQuery.data?.map((d) => (
            <Card key={d.id}>
              <CardHeader className="flex flex-row items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <div className="w-9 h-9 rounded-lg bg-primary-soft text-primary flex items-center justify-center">
                    <Building2 className="h-4 w-4" />
                  </div>
                  <div>
                    <CardTitle className="text-sm">{d.name}</CardTitle>
                    <p className="text-[11px] font-mono text-ink-muted">{d.code}</p>
                  </div>
                </div>
                <Badge variant="default" className="tabular-nums">
                  <Clock className="h-3 w-3" /> {d.sla_hours}h SLA
                </Badge>
              </CardHeader>
              <CardContent className="space-y-3">
                <p className="text-xs text-ink-secondary line-clamp-2">{d.description}</p>
                <div className="grid grid-cols-3 gap-2 pt-2 border-t border-violet-border/60 text-center">
                  <div>
                    <p className="text-lg font-bold text-ink tabular-nums">{d.officer_count}</p>
                    <p className="text-[11px] text-ink-secondary">Officers</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-ink tabular-nums">{d.total_complaints}</p>
                    <p className="text-[11px] text-ink-secondary">Assigned</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-emerald-600 tabular-nums">{d.resolved_complaints}</p>
                    <p className="text-[11px] text-ink-secondary">Resolved</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <DataTable
        data={officersQuery.data ?? []}
        columns={officerCols}
        keyExtractor={(r) => r.id}
        isLoading={officersQuery.isLoading}
        toolbar={
          <span className="inline-flex items-center gap-2 text-sm font-semibold text-ink">
            <Users className="h-4 w-4 text-primary" />
            Municipal Field Personnel
          </span>
        }
      />
    </div>
  );
}
