export type RoleName =
  | "citizen"
  | "field_officer"
  | "department_supervisor"
  | "department_admin"
  | "city_admin";

export interface UserSummary {
  id: number;
  email: string;
  full_name: string;
  phone?: string | null;
  is_active: boolean;
  roles: RoleName[];
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: UserSummary;
}
