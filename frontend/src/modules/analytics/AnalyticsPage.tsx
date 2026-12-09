import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Card, CardContent, CardHeader, CardTitle, Skeleton } from "@/components/ui";
import { api } from "@/services/api";

const COLORS = ["#6D4AFF", "#8B7EC8", "#16A34A", "#D97706", "#DC2626", "#4F46E5"];

export function AnalyticsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["overview-analytics"],
    queryFn: async () =>
      (
        await api.get<{
          kpis: Record<string, number>;
          by_category: Array<{ name: string; count: number }>;
          by_priority: Array<{ priority: string; count: number }>;
          by_department: Array<{ department: string; total: number; resolved: number; rate: number }>;
        }>("/analytics/overview")
      ).data,
  });

  if (isLoading) return <Skeleton className="h-96 w-full" />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-ink">City Analytics</h1>
        <p className="text-sm text-ink-secondary">
          Live multi-dimensional metrics computed directly from PostgreSQL.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card><CardContent><p className="text-xs text-ink-secondary">Active Water Issues</p><p className="text-2xl font-bold text-ink mt-1 tabular-nums">{data?.kpis.active_water_issues ?? 0}</p></CardContent></Card>
        <Card><CardContent><p className="text-xs text-ink-secondary">Open Road Issues</p><p className="text-2xl font-bold text-ink mt-1 tabular-nums">{data?.kpis.open_road_issues ?? 0}</p></CardContent></Card>
        <Card><CardContent><p className="text-xs text-ink-secondary">Waste Efficiency</p><p className="text-2xl font-bold text-primary mt-1 tabular-nums">{data?.kpis.waste_efficiency_percent ?? 0}%</p></CardContent></Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader><CardTitle>Priority Distribution</CardTitle></CardHeader>
          <CardContent className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={data?.by_priority ?? []} dataKey="count" nameKey="priority" outerRadius={95} label>
                  {(data?.by_priority ?? []).map((_, idx) => (
                    <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle>Department Resolution Rate (%)</CardTitle></CardHeader>
          <CardContent className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.by_department ?? []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E4E0F2" />
                <XAxis dataKey="department" tick={{ fontSize: 11, fill: "#5C5870" }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: "#5C5870" }} />
                <Tooltip />
                <Bar dataKey="rate" fill="#6D4AFF" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
