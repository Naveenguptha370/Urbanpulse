import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { CheckCircle2, ClipboardList, Clock, PlusCircle } from "lucide-react";
import { Badge, Button, Card, CardContent, CardHeader, CardTitle, Skeleton } from "@/components/ui";
import { useAuth } from "@/modules/auth/AuthContext";
import { api } from "@/services/api";
import type { PaginatedComplaints } from "@/types/complaint";

interface CitizenActivity {
  total_complaints: number;
  open_complaints: number;
  resolved_complaints: number;
  unread_notifications: number;
}

export function CitizenDashboardPage() {
  const { user } = useAuth();

  const activityQuery = useQuery({
    queryKey: ["citizen-activity"],
    queryFn: async () => (await api.get<CitizenActivity>("/users/me/activity")).data,
  });

  const complaintsQuery = useQuery({
    queryKey: ["my-complaints", 1],
    queryFn: async () =>
      (await api.get<PaginatedComplaints>("/complaints", { params: { page: 1, page_size: 5 } }))
        .data,
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">
            Welcome, {user?.full_name ?? "Citizen"}
          </h1>
          <p className="text-sm text-ink-secondary mt-1">
            Track your civic issue reports and city resolution updates.
          </p>
        </div>
        <Link to="/portal/complaints/new">
          <Button>
            <PlusCircle className="h-4 w-4" />
            Report New Issue
          </Button>
        </Link>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {activityQuery.isLoading ? (
          Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-28" />)
        ) : (
          <>
            <Card>
              <CardContent className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-medium text-ink-secondary">Total Reports</p>
                  <p className="text-2xl font-bold text-ink mt-1 tabular-nums">
                    {activityQuery.data?.total_complaints ?? 0}
                  </p>
                </div>
                <div className="w-10 h-10 rounded-xl bg-primary-soft text-primary flex items-center justify-center">
                  <ClipboardList className="h-5 w-5" />
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-medium text-ink-secondary">Active / Open</p>
                  <p className="text-2xl font-bold text-amber-600 mt-1 tabular-nums">
                    {activityQuery.data?.open_complaints ?? 0}
                  </p>
                </div>
                <div className="w-10 h-10 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center">
                  <Clock className="h-5 w-5" />
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-medium text-ink-secondary">Resolved</p>
                  <p className="text-2xl font-bold text-emerald-600 mt-1 tabular-nums">
                    {activityQuery.data?.resolved_complaints ?? 0}
                  </p>
                </div>
                <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
                  <CheckCircle2 className="h-5 w-5" />
                </div>
              </CardContent>
            </Card>
          </>
        )}
      </div>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Recent Complaints</CardTitle>
          <Link to="/portal/complaints" className="text-xs font-medium text-primary hover:underline">
            View all →
          </Link>
        </CardHeader>
        <CardContent>
          {complaintsQuery.isLoading ? (
            <Skeleton className="h-32 w-full" />
          ) : (complaintsQuery.data?.items.length ?? 0) === 0 ? (
            <p className="text-sm text-ink-secondary">
              You have not submitted any complaints yet.
            </p>
          ) : (
            <div className="divide-y divide-violet-border/60">
              {complaintsQuery.data?.items.map((c) => (
                <Link
                  key={c.id}
                  to={`/portal/complaints/${c.id}`}
                  className="py-3 flex items-center justify-between gap-4 hover:bg-canvas/50 px-2 rounded-lg transition-colors"
                >
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-ink truncate">{c.title}</p>
                    <p className="text-xs text-ink-secondary">
                      {c.complaint_code} • {c.category_name}
                    </p>
                  </div>
                  <Badge variant="default" className="capitalize shrink-0">
                    {c.status.replace("_", " ")}
                  </Badge>
                </Link>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
