export type Role = "member" | "manager";
export type LoanStatus = "requested" | "approved" | "rejected" | "returned";

export interface Session {
  token: string;
  username: string;
  role: Role;
}

export interface Item {
  id: number;
  name: string;
  total_quantity: number;
  available: number;
}

export interface Loan {
  id: number;
  item_id: number;
  item_name: string;
  borrower: string;
  quantity: number;
  due_date: string;
  status: LoanStatus;
  overdue: boolean;
  // 서버는 늘 보낸다. 이 항목이 없던 때 쓴 코드도 타입 검사를 통과하게 선택 항목으로 둔다.
  extended?: boolean;
  requested_at: string;
  reject_reason: string | null;
}

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function call<T>(method: string, path: string, token?: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  const response = await fetch(`/api${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) throw new ApiError(response.status, await errorMessage(response));
  return (response.status === 204 ? undefined : await response.json()) as T;
}

async function errorMessage(response: Response): Promise<string> {
  const body: unknown = await response.json().catch(() => null);
  const detail = (body as { detail?: unknown } | null)?.detail;
  if (typeof detail === "string") return detail;
  // 형식 검사에 걸리면 서버가 항목별 목록을 돌려준다.
  if (response.status === 422) return "입력값을 확인해 주세요";
  return "요청을 처리하지 못했습니다";
}

export const login = (username: string, password: string) =>
  call<Session>("POST", "/login", undefined, { username, password });

export const logout = (token: string) => call<void>("POST", "/logout", token);

export const listItems = (token: string) => call<Item[]>("GET", "/items", token);

export const createItem = (token: string, name: string, totalQuantity: number) =>
  call<Item>("POST", "/items", token, { name, total_quantity: totalQuantity });

export const listLoans = (token: string) => call<Loan[]>("GET", "/loans", token);

export const requestLoan = (token: string, itemId: number, quantity: number, dueDate: string) =>
  call<Loan>("POST", "/loans", token, { item_id: itemId, quantity, due_date: dueDate });

export const approveLoan = (token: string, id: number) =>
  call<Loan>("POST", `/loans/${id}/approve`, token);

export const rejectLoan = (token: string, id: number, reason: string) =>
  call<Loan>("POST", `/loans/${id}/reject`, token, { reason });

export const returnLoan = (token: string, id: number) =>
  call<Loan>("POST", `/loans/${id}/return`, token);

export const extendLoan = (token: string, id: number, dueDate: string) =>
  call<Loan>("POST", `/loans/${id}/extend`, token, { due_date: dueDate });
