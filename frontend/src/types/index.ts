export type UserRole = "user" | "operator";
export type TokenStatus = "waiting" | "called" | "completed" | "cancelled";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  created_at: string;
}

export interface Queue {
  id: number;
  name: string;
  location: string;
  is_active: boolean;
  current_token_number: number;
  last_issued_number: number;
  waiting_count: number;
  estimated_wait_minutes: number;
}

export interface QueueToken {
  id: number;
  queue_id: number;
  user_id: number;
  token_number: number;
  status: TokenStatus;
  created_at: string;
  called_at: string | null;
  completed_at: string | null;
}

export interface CallNextResponse {
  queue_id: number;
  completed_token_number: number | null;
  called_token: QueueToken | null;
  message: string;
}