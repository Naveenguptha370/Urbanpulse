export interface AdminUserRecord {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  roles: string[];
}

export interface AuditLogRecord {
  id: number;
  actor_email?: string | null;
  action: string;
  entity_type: string;
  details?: string | null;
  created_at: string;
}
