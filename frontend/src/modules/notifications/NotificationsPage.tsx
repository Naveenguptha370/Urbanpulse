import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, CheckCheck, Megaphone } from "lucide-react";
import { Badge, Button, Card, CardContent, CardHeader, CardTitle, Skeleton, useToast } from "@/components/ui";
import { api } from "@/services/api";

interface NotificationItem {
  id: number;
  title: string;
  message: string;
  category: string;
  is_read: boolean;
  created_at: string;
}

interface AnnouncementItem {
  id: number;
  title: string;
  body: string;
  created_at: string;
}

export function NotificationsPage() {
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const notifsQuery = useQuery({
    queryKey: ["notifications"],
    queryFn: async () => (await api.get<NotificationItem[]>("/notifications")).data,
  });

  const announcementsQuery = useQuery({
    queryKey: ["announcements"],
    queryFn: async () => (await api.get<AnnouncementItem[]>("/notifications/announcements")).data,
  });

  const markAllMutation = useMutation({
    mutationFn: async () => (await api.post("/notifications/read-all")).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
      notify("Updated", "All notifications marked as read.", "success");
    },
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-ink">Notifications & Announcements</h1>
          <p className="text-sm text-ink-secondary">Alerts, task updates, and city-wide announcements.</p>
        </div>
        <Button variant="outline" size="sm" onClick={() => markAllMutation.mutate()}>
          <CheckCheck className="h-4 w-4" />
          Mark All Read
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="inline-flex items-center gap-2">
              <Bell className="h-4 w-4 text-primary" />
              My Notifications
            </CardTitle>
          </CardHeader>
          <CardContent>
            {notifsQuery.isLoading ? (
              <Skeleton className="h-40 w-full" />
            ) : (notifsQuery.data?.length ?? 0) === 0 ? (
              <p className="text-sm text-ink-secondary">No notifications yet.</p>
            ) : (
              <div className="divide-y divide-violet-border/60">
                {notifsQuery.data?.map((n) => (
                  <div key={n.id} className="py-3 flex items-start justify-between gap-3">
                    <div>
                      <p className="text-sm font-medium text-ink">{n.title}</p>
                      <p className="text-xs text-ink-secondary mt-0.5">{n.message}</p>
                    </div>
                    <Badge variant={n.is_read ? "neutral" : "default"}>
                      {n.is_read ? "Read" : "New"}
                    </Badge>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="inline-flex items-center gap-2">
              <Megaphone className="h-4 w-4 text-primary" />
              Municipal Announcements
            </CardTitle>
          </CardHeader>
          <CardContent>
            {announcementsQuery.isLoading ? (
              <Skeleton className="h-40 w-full" />
            ) : (announcementsQuery.data?.length ?? 0) === 0 ? (
              <p className="text-sm text-ink-secondary">No active announcements.</p>
            ) : (
              <div className="space-y-4">
                {announcementsQuery.data?.map((a) => (
                  <div key={a.id} className="p-3 rounded-lg bg-canvas border border-violet-border/70">
                    <p className="text-sm font-semibold text-ink">{a.title}</p>
                    <p className="text-xs text-ink-secondary mt-1">{a.body}</p>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
