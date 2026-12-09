import { useState } from "react";
import { useForm } from "react-hook-form";
import { useNavigate } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle, Input, Label, Select, Textarea, useToast } from "@/components/ui";
import { api } from "@/services/api";
import type { ComplaintCategory, ComplaintItem } from "@/types/complaint";

const schema = z.object({
  category_id: z.coerce.number().min(1, "Select a category"),
  title: z.string().min(5, "Title must be at least 5 characters"),
  description: z.string().min(10, "Provide a clear description (min 10 chars)"),
  priority: z.enum(["low", "medium", "high", "critical"]),
  address_line: z.string().min(3, "Street address is required"),
  landmark: z.string().optional(),
  latitude: z.coerce.number().min(-90).max(90),
  longitude: z.coerce.number().min(-180).max(180),
});

type FormValues = z.infer<typeof schema>;

export function SubmitComplaintPage() {
  const navigate = useNavigate();
  const { notify } = useToast();
  const queryClient = useQueryClient();
  const [imageFile, setImageFile] = useState<File | null>(null);

  const categoriesQuery = useQuery({
    queryKey: ["complaint-categories"],
    queryFn: async () =>
      (await api.get<ComplaintCategory[]>("/complaints/categories")).data,
  });

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      priority: "medium",
      latitude: 12.9716,
      longitude: 77.5946,
    },
  });

  const onSubmit = async (values: FormValues) => {
    try {
      const { data } = await api.post<ComplaintItem>("/complaints", {
        category_id: values.category_id,
        title: values.title,
        description: values.description,
        priority: values.priority,
        location: {
          address_line: values.address_line,
          landmark: values.landmark,
          latitude: values.latitude,
          longitude: values.longitude,
        },
      });

      if (imageFile) {
        const formData = new FormData();
        formData.append("file", imageFile);
        await api.post(`/complaints/${data.id}/attachments`, formData, {
          headers: { "Content-Type": "multipart/form-data" },
        });
      }

      queryClient.invalidateQueries({ queryKey: ["my-complaints"] });
      notify("Complaint submitted", `Tracking ID: ${data.complaint_code}`, "success");
      navigate(`/portal/complaints/${data.id}`);
    } catch (err) {
      notify("Submission failed", err instanceof Error ? err.message : "Error", "error");
    }
  };

  return (
    <Card className="max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle>Report a Civic Issue</CardTitle>
        <CardDescription>
          Submit details and optional photo evidence for municipal triage.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="category_id">Issue Category</Label>
              <Select
                id="category_id"
                error={errors.category_id?.message}
                {...register("category_id")}
              >
                <option value="">Select category...</option>
                {categoriesQuery.data?.map((cat) => (
                  <option key={cat.id} value={cat.id}>
                    {cat.name}
                  </option>
                ))}
              </Select>
            </div>
            <div>
              <Label htmlFor="priority">Priority</Label>
              <Select id="priority" error={errors.priority?.message} {...register("priority")}>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </Select>
            </div>
          </div>

          <div>
            <Label htmlFor="title">Issue Title</Label>
            <Input
              id="title"
              placeholder="e.g., Broken water main on 5th Avenue"
              error={errors.title?.message}
              {...register("title")}
            />
          </div>

          <div>
            <Label htmlFor="description">Detailed Description</Label>
            <Textarea
              id="description"
              placeholder="Describe the severity, duration, and exact spot..."
              error={errors.description?.message}
              {...register("description")}
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="address_line">Location Address</Label>
              <Input
                id="address_line"
                placeholder="Street name / sector"
                error={errors.address_line?.message}
                {...register("address_line")}
              />
            </div>
            <div>
              <Label htmlFor="landmark">Nearby Landmark (optional)</Label>
              <Input id="landmark" placeholder="Near central park" {...register("landmark")} />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="latitude">Latitude</Label>
              <Input
                id="latitude"
                type="number"
                step="0.0001"
                error={errors.latitude?.message}
                {...register("latitude")}
              />
            </div>
            <div>
              <Label htmlFor="longitude">Longitude</Label>
              <Input
                id="longitude"
                type="number"
                step="0.0001"
                error={errors.longitude?.message}
                {...register("longitude")}
              />
            </div>
          </div>

          <div>
            <Label htmlFor="photo">Photo Evidence (JPEG/PNG/WEBP, max 5MB)</Label>
            <input
              id="photo"
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={(e) => setImageFile(e.target.files?.[0] ?? null)}
              className="block w-full text-sm text-ink-secondary file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border file:border-violet-border file:text-xs file:font-medium file:bg-primary-soft file:text-primary"
            />
          </div>

          <Button type="submit" className="w-full" isLoading={isSubmitting}>
            Submit Complaint
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
