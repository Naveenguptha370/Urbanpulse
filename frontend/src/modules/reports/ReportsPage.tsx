import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Download, FileSpreadsheet, FileText } from "lucide-react";
import { Badge, Button, Card, CardContent, DataTable, Select, useToast, type ColumnDef } from "@/components/ui";
import { api } from "@/services/api";

interface ReportRow {
  complaint_code: string;
  title: string;
  category: string;
  department: string;
  priority: string;
  status: string;
  created_at: string;
}

export function ReportsPage() {
  const { notify } = useToast();
  const [reportType, setReportType] = useState("complaints");

  const { data, isLoading } = useQuery({
    queryKey: ["report-preview", reportType],
    queryFn: async () =>
      (
        await api.get<{ report_type: string; row_count: number; rows: ReportRow[] }>(
          "/reports/generate",
          { params: { report_type: reportType } }
        )
      ).data,
  });

  const downloadExport = async (format: "csv" | "pdf") => {
    try {
      const res = await api.get("/reports/export", {
        params: { format_type: format },
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement("a");
      a.href = url;
      a.download = `urbanpulse_report.${format}`;
      a.click();
      window.URL.revokeObjectURL(url);
      notify("Export ready", `Downloaded ${format.toUpperCase()} report.`, "success");
    } catch (err) {
      notify("Export failed", err instanceof Error ? err.message : "Error", "error");
    }
  };

  const columns: ColumnDef<ReportRow>[] = [
    { key: "code", header: "Code", render: (r) => <span className="font-mono text-xs text-primary font-semibold">{r.complaint_code}</span> },
    { key: "title", header: "Title", render: (r) => r.title },
    { key: "category", header: "Category", render: (r) => r.category },
    { key: "department", header: "Department", render: (r) => r.department },
    { key: "priority", header: "Priority", render: (r) => <Badge variant="neutral" className="capitalize">{r.priority}</Badge> },
    { key: "status", header: "Status", render: (r) => <Badge variant="default" className="capitalize">{r.status.replace("_", " ")}</Badge> },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-ink">Reports Center</h1>
          <p className="text-sm text-ink-secondary">Generate and export Daily, Weekly, Monthly, and Department reports.</p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" onClick={() => downloadExport("csv")}>
            <FileSpreadsheet className="h-4 w-4" />
            Export CSV
          </Button>
          <Button onClick={() => downloadExport("pdf")}>
            <FileText className="h-4 w-4" />
            Export PDF
          </Button>
        </div>
      </div>

      <Card>
        <CardContent className="p-4 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <Download className="h-4 w-4 text-primary" />
            <Select value={reportType} onChange={(e) => setReportType(e.target.value)}>
              <option value="complaints">Complaint Summary Report</option>
              <option value="daily">Daily Operations Report</option>
              <option value="weekly">Weekly Performance Report</option>
              <option value="monthly">Monthly Executive Report</option>
              <option value="department">Department SLA Report</option>
            </Select>
          </div>
          <span className="text-xs text-ink-secondary tabular-nums">
            {data?.row_count ?? 0} records
          </span>
        </CardContent>
      </Card>

      <DataTable
        data={data?.rows ?? []}
        columns={columns}
        keyExtractor={(r) => r.complaint_code}
        isLoading={isLoading}
      />
    </div>
  );
}
