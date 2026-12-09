import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ShieldCheck, Users } from "lucide-react";
import { Badge, DataTable, Select, useToast, type ColumnDef } from "@/components/ui";
import { api } from "@/services/api";

interface AdminUser {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  roles: string[];
}

interface AuditLog {
  id: number;
  actor_email?: string | null;
  action: string;
  entity_type: string;
  details?: string | null;
  created_at: string;
}

export function SettingsAdminPage() {
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const usersQuery = useQuery({
    queryKey: ["admin-users"],
    queryFn: async () => (await api.get<AdminUser[]>("/admin/users")).data,
  });

  const logsQuery = useQuery({
    queryKey: ["admin-audit-logs"],
    queryFn: async () => (await api.get<AuditLog[]>("/admin/audit-logs")).data,
  });

  const roleMutation = useMutation({
    mutationFn: async ({ userId, roleName }: { userId: number; roleName: string }) =>
      (await api.post(`/admin/users/${userId}/role`, { role_name: roleName })).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
      queryClient.invalidateQueries({ queryKey: ["admin-audit-logs"] });
      notify("Role updated", "User role updated and logged.", "success");
    },
    onError: (err) => notify("Permission denied", err.message, "error"),
  });

  const userCols: ColumnDef<AdminUser>[] = [
    { key: "name", header: "User", render: (r) => <div><p className="font-medium text-ink">{r.full_name}</p><p className="text-xs text-ink-secondary">{r.email}</p></div> },
    { key: "role", header: "Current Role", render: (r) => <Badge variant="default">{r.roles.join(", ")}</Badge> },
    {
      key: "assign",
      header: "Change Role",
      render: (r) => (
        <Select
          value={r.roles[0] ?? "citizen"}
          onChange={(e) => roleMutation.mutate({ userId: r.id, roleName: e.target.value })}
        >
          <option value="citizen">Citizen</option>
          <option value="field_officer">Field Officer</option>
          <option value="department_supervisor">Department Supervisor</option>
          <option value="department_admin">Department Administrator</option>
          <option value="city_admin">City Administrator</option>
        </Select>
      ),
    },
  ];

  const logCols: ColumnDef<AuditLog>[] = [
    { key: "action", header: "Action", render: (r) => <Badge variant="info">{r.action}</Badge> },
    { key: "actor", header: "Actor", render: (r) => r.actor_email ?? "System" },
    { key: "details", header: "Details", render: (r) => r.details ?? "—" },
    { key: "time", header: "Timestamp", render: (r) => <span className="text-xs text-ink-secondary tabular-nums">{new Date(r.created_at).toLocaleString()}</span> },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-ink">Settings & Administration</h1>
        <p className="text-sm text-ink-secondary">User role management, system governance, and immutable audit logs.</p>
      </div>

      <DataTable
        data={usersQuery.data ?? []}
        columns={userCols}
        keyExtractor={(r) => r.id}
        isLoading={usersQuery.isLoading}
        toolbar={
          <span className="inline-flex items-center gap-2 text-sm font-semibold text-ink">
            <Users className="h-4 w-4 text-primary" />
            Users & Roles
          </span>
        }
      />

      <DataTable
        data={logsQuery.data ?? []}
        columns={logCols}
        keyExtractor={(r) => r.id}
        isLoading={logsQuery.isLoading}
        toolbar={
          <span className="inline-flex items-center gap-2 text-sm font-semibold text-ink">
            <ShieldCheck className="h-4 w-4 text-primary" />
            Security Audit Logs
          </span>
        }
      />
    </div>
  );
}
