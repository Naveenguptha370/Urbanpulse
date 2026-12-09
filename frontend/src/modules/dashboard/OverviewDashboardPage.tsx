import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { CheckCircle2, ClipboardList, Clock, Trash2 } from "lucide-react";
import { Badge, Card, CardContent, CardHeader, CardTitle, Skeleton } from "@/components/ui";
import { useAuth } from "@/modules/auth/AuthContext";
import { api } from "@/services/api";
import type { PaginatedComplaints } from "@/types/complaint";

interface OverviewData {
  kpis: {
    total_complaints: number;
    resolved_complaints: number;
    pending_complaints: number;
    resolution_rate: number;
    waste_efficiency_percent: number;
    active_water_issues: number;
    open_road_issues: number;
  };
  by_category: Array<{ name: string; count: number }>;
  by_department: Array<{ department: string; total: number; resolved: number; rate: number }>;
  by_priority: Array<{ priority: string; count: number }>;
}

export function OverviewDashboardPage() {
  const { user } = useAuth();

  const analyticsQuery = useQuery({
    queryKey: ["overview-analytics"],
    queryFn: async () => (await api.get<OverviewData>("/analytics/overview")).data,
  });

  const recentQuery = useQuery({
    queryKey: ["recent-complaints"],
    queryFn: async () =>
      (await api.get<PaginatedComplaints>("/complaints", { params: { page: 1, page_size: 5 } })).data,
  });

  const kpis = analyticsQuery.data?.kpis;

  return (
    <div className="space-y-6">
      <div className="bg-surface border border-violet-border rounded-xl p-6 shadow-card flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">
            Welcome back, {user?.full_name ?? "Municipal Officer"}
          </h1>
          <p className="text-sm text-ink-secondary mt-1">
            Real-time municipal operations intelligence across all city departments.
          </p>
        </div>
        <Badge variant="default" className="self-start sm:self-center">
          Resolution Rate: {kpis?.resolution_rate ?? 0}%
        </Badge>
      </div>

      {analyticsQuery.isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-28" />)}
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card>
            <CardContent className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-ink-secondary">Total Complaints</p>
                <p className="text-2xl font-bold text-ink mt-1 tabular-nums">{kpis?.total_complaints ?? 0}</p>
              </div>
              <div className="w-10 h-10 rounded-xl bg-primary-soft text-primary flex items-center justify-center">
                <ClipboardList className="h-5 w-5" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-ink-secondary">Resolved</p>
                <p className="text-2xl font-bold text-emerald-600 mt-1 tabular-nums">{kpis?.resolved_complaints ?? 0}</p>
              </div>
              <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
                <CheckCircle2 className="h-5 w-5" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-ink-secondary">Pending Triage</p>
                <p className="text-2xl font-bold text-amber-600 mt-1 tabular-nums">{kpis?.pending_complaints ?? 0}</p>
              </div>
              <div className="w-10 h-10 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center">
                <Clock className="h-5 w-5" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-ink-secondary">Waste Efficiency</p>
                <p className="text-2xl font-bold text-primary mt-1 tabular-nums">{kpis?.waste_efficiency_percent ?? 0}%</p>
              </div>
              <div className="w-10 h-10 rounded-xl bg-primary-soft text-primary flex items-center justify-center">
                <Trash2 className="h-5 w-5" />
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader><CardTitle>Complaints by Category</CardTitle></CardHeader>
          <CardContent className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analyticsQuery.data?.by_category ?? []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E4E0F2" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#5C5870" }} />
                <YAxis tick={{ fontSize: 11, fill: "#5C5870" }} />
                <Tooltip />
                <Bar dataKey="count" fill="#6D4AFF" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle>Department Resolution Performance</CardTitle></CardHeader>
          <CardContent className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analyticsQuery.data?.by_department ?? []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E4E0F2" />
                <XAxis dataKey="department" tick={{ fontSize: 11, fill: "#5C5870" }} />
                <YAxis tick={{ fontSize: 11, fill: "#5C5870" }} />
                <Tooltip />
                <Bar dataKey="total" fill="#8B7EC8" radius={[6, 6, 0, 0]} />
                <Bar dataKey="resolved" fill="#16A34A" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader><CardTitle>Recent Complaints</CardTitle></CardHeader>
        <CardContent>
          {(recentQuery.data?.items.length ?? 0) === 0 ? (
            <p className="text-sm text-ink-secondary">No complaints recorded yet.</p>
          ) : (
            <div className="divide-y divide-violet-border/60">
              {recentQuery.data?.items.map((c) => (
                <div key={c.id} className="py-3 flex items-center justify-between gap-4">
                  <div>
                    <p className="text-sm font-medium text-ink">{c.title}</p>
                    <p className="text-xs text-ink-secondary">{c.complaint_code} • {c.category_name}</p>
                  </div>
                  <Badge variant="default" className="capitalize">{c.status.replace("_", " ")}</Badge>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
