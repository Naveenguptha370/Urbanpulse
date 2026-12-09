import { useState } from "react";
import { useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { MapPin, Star } from "lucide-react";
import { Badge, Button, Card, CardContent, CardHeader, CardTitle, ErrorState, Label, Skeleton, Textarea, useToast } from "@/components/ui";
import { api } from "@/services/api";
import type { ComplaintItem } from "@/types/complaint";

export function ComplaintDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { notify } = useToast();
  const queryClient = useQueryClient();
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState("");

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["complaint", id],
    queryFn: async () => (await api.get<ComplaintItem>(`/complaints/${id}`)).data,
    enabled: Boolean(id),
  });

  const feedbackMutation = useMutation({
    mutationFn: async () =>
      (await api.post(`/complaints/${id}/feedback`, { rating, comment })).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["complaint", id] });
      notify("Feedback submitted", "Thank you for rating the resolution.", "success");
    },
    onError: (err) => notify("Unable to submit feedback", err.message, "error"),
  });

  if (isLoading) return <Skeleton className="h-96 w-full" />;
  if (isError || !data) return <ErrorState onRetry={() => refetch()} />;

  const canRate =
    ["resolved", "verified", "closed"].includes(data.status) && !data.feedback;

  return (
    <div className="space-y-6 max-w-4xl">
      <Card>
        <CardHeader className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <p className="font-mono text-xs text-primary font-semibold">{data.complaint_code}</p>
            <CardTitle className="text-xl mt-0.5">{data.title}</CardTitle>
          </div>
          <div className="flex items-center gap-2">
            <Badge variant="neutral" className="capitalize">
              {data.priority}
            </Badge>
            <Badge variant="default" className="capitalize">
              {data.status.replace("_", " ")}
            </Badge>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <p className="text-sm text-ink leading-relaxed">{data.description}</p>
          <div className="flex flex-wrap gap-4 text-xs text-ink-secondary pt-2 border-t border-violet-border/60">
            <span>Category: <strong className="text-ink">{data.category_name}</strong></span>
            <span>Department: <strong className="text-ink">{data.department_name ?? "Pending Triage"}</strong></span>
            {data.location && (
              <span className="inline-flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5 text-primary" />
                {data.location.address_line}
              </span>
            )}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Status Timeline</CardTitle>
        </CardHeader>
        <CardContent>
          <ol className="space-y-4 border-l-2 border-violet-border pl-4">
            {data.status_history.map((item) => (
              <li key={item.id} className="relative">
                <span className="absolute -left-[21px] top-1.5 w-2.5 h-2.5 rounded-full bg-primary" />
                <p className="text-sm font-semibold text-ink capitalize">
                  {item.to_status.replace("_", " ")}
                </p>
                {item.notes && <p className="text-xs text-ink-secondary mt-0.5">{item.notes}</p>}
                <p className="text-[11px] text-ink-muted mt-0.5">
                  {new Date(item.created_at).toLocaleString()}
                </p>
              </li>
            ))}
          </ol>
        </CardContent>
      </Card>

      {data.feedback && (
        <Card>
          <CardHeader>
            <CardTitle>Citizen Feedback</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-1 text-amber-500 mb-2">
              {Array.from({ length: data.feedback.rating }).map((_, i) => (
                <Star key={i} className="h-4 w-4 fill-current" />
              ))}
            </div>
            <p className="text-sm text-ink-secondary">{data.feedback.comment || "No comment"}</p>
          </CardContent>
        </Card>
      )}

      {canRate && (
        <Card>
          <CardHeader>
            <CardTitle>Rate Resolution Quality</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Rating (1–5)</Label>
              <div className="flex gap-2">
                {[1, 2, 3, 4, 5].map((num) => (
                  <Button
                    key={num}
                    type="button"
                    size="sm"
                    variant={rating === num ? "primary" : "outline"}
                    onClick={() => setRating(num)}
                  >
                    {num} ★
                  </Button>
                ))}
              </div>
            </div>
            <div>
              <Label htmlFor="fb-comment">Comment (optional)</Label>
              <Textarea
                id="fb-comment"
                value={comment}
                onChange={(e) => setComment(e.target.value)}
                placeholder="Share your experience with the municipal resolution..."
              />
            </div>
            <Button onClick={() => feedbackMutation.mutate()} isLoading={feedbackMutation.isPending}>
              Submit Feedback
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
