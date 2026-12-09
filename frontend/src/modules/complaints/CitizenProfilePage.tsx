import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle, Input, Label, Skeleton, useToast } from "@/components/ui";
import { api } from "@/services/api";

interface ProfileData {
  user_id: number;
  full_name: string;
  email: string;
  phone?: string | null;
  address_line?: string | null;
  ward_number?: string | null;
  postal_code?: string | null;
  notify_email: boolean;
  notify_in_app: boolean;
  notify_announcements: boolean;
}

export function CitizenProfilePage() {
  const { notify } = useToast();
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["citizen-profile"],
    queryFn: async () => (await api.get<ProfileData>("/users/me/profile")).data,
  });

  const { register, handleSubmit, reset } = useForm<ProfileData>();

  useEffect(() => {
    if (data) reset(data);
  }, [data, reset]);

  const mutation = useMutation({
    mutationFn: async (values: ProfileData) =>
      (await api.patch<ProfileData>("/users/me/profile", values)).data,
    onSuccess: (updated) => {
      queryClient.setQueryData(["citizen-profile"], updated);
      notify("Profile saved", "Your address and preferences were updated.", "success");
    },
    onError: (err) => {
      notify("Update failed", err.message, "error");
    },
  });

  if (isLoading) return <Skeleton className="h-80 w-full" />;

  return (
    <Card className="max-w-2xl">
      <CardHeader>
        <CardTitle>Citizen Profile & Preferences</CardTitle>
        <CardDescription>Manage your contact address, ward, and alerts.</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit((v) => mutation.mutate(v))} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="full_name">Full Name</Label>
              <Input id="full_name" {...register("full_name")} />
            </div>
            <div>
              <Label htmlFor="phone">Phone</Label>
              <Input id="phone" {...register("phone")} />
            </div>
          </div>
          <div>
            <Label htmlFor="address_line">Street Address</Label>
            <Input id="address_line" {...register("address_line")} />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="ward_number">Ward / Zone</Label>
              <Input id="ward_number" {...register("ward_number")} />
            </div>
            <div>
              <Label htmlFor="postal_code">Postal Code</Label>
              <Input id="postal_code" {...register("postal_code")} />
            </div>
          </div>

          <div className="pt-2 space-y-2 border-t border-violet-border/70">
            <p className="text-sm font-medium text-ink">Notification Preferences</p>
            <label className="flex items-center gap-2 text-sm text-ink-secondary">
              <input type="checkbox" {...register("notify_in_app")} className="rounded" />
              In-app complaint status updates
            </label>
            <label className="flex items-center gap-2 text-sm text-ink-secondary">
              <input type="checkbox" {...register("notify_email")} className="rounded" />
              Email notifications
            </label>
            <label className="flex items-center gap-2 text-sm text-ink-secondary">
              <input type="checkbox" {...register("notify_announcements")} className="rounded" />
              Municipal announcements
            </label>
          </div>

          <Button type="submit" isLoading={mutation.isPending}>
            Save Changes
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
