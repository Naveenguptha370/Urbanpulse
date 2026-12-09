export interface ComplaintCategory {
  id: number;
  slug: string;
  name: string;
  description?: string | null;
  default_department_id?: number | null;
}

export interface ComplaintLocation {
  id: number;
  zone_id?: number | null;
  address_line: string;
  landmark?: string | null;
  postal_code?: string | null;
  latitude: number;
  longitude: number;
}

export interface StatusHistoryItem {
  id: number;
  from_status?: string | null;
  to_status: string;
  notes?: string | null;
  changed_by_id?: number | null;
  created_at: string;
}

export interface FeedbackItem {
  id: number;
  rating: number;
  comment?: string | null;
  created_at: string;
}

export interface ComplaintItem {
  id: number;
  complaint_code: string;
  citizen_id: number;
  citizen_name: string;
  category_id: number;
  category_name: string;
  department_id?: number | null;
  department_name?: string | null;
  title: string;
  description: string;
  priority: "low" | "medium" | "high" | "critical";
  status: string;
  rejection_reason?: string | null;
  reopen_reason?: string | null;
  location?: ComplaintLocation | null;
  status_history: StatusHistoryItem[];
  feedback?: FeedbackItem | null;
  created_at: string;
  updated_at: string;
}

export interface PaginatedComplaints {
  items: ComplaintItem[];
  total: number;
  page: number;
  page_size: number;
}
