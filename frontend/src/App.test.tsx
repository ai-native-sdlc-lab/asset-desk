import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, test, vi } from "vitest";
import type { Loan, Role } from "./api";
import { App } from "./App";
import { seoulDate } from "./RequestForm";

type Reply = [status: number, body?: unknown];

const LOAN: Loan = {
  id: 7,
  item_id: 1,
  item_name: "노트북",
  borrower: "member",
  quantity: 2,
  due_date: "2026-03-20",
  status: "requested",
  overdue: false,
  requested_at: "2026-03-10T00:00:00Z",
  reject_reason: null,
};

/** "METHOD /경로"별 응답을 정한다. 정하지 않은 요청이 오면 실패한다. */
function stubApi(replies: Record<string, Reply>) {
  const fetchMock = vi.fn(async (url: string, init: RequestInit) => {
    const reply = replies[`${init.method} ${url}`];
    if (!reply) throw new Error(`예상하지 못한 요청: ${init.method} ${url}`);
    const [status, body] = reply;
    return new Response(body === undefined ? null : JSON.stringify(body), { status });
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

function signedIn(username: string, role: Role, loans: Loan[]): Record<string, Reply> {
  return {
    "POST /api/login": [200, { token: "t", username, role }],
    "GET /api/items": [200, [{ id: 1, name: "노트북", total_quantity: 3, available: 3 }]],
    "GET /api/loans": [200, loans],
  };
}

async function logIn() {
  render(<App />);
  await userEvent.type(screen.getByLabelText("사용자 이름"), "someone");
  await userEvent.type(screen.getByLabelText("비밀번호"), "test-password-1");
  await userEvent.click(screen.getByRole("button", { name: "로그인" }));
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("로그인에 실패하면 서버의 메시지를 보여준다", async () => {
  stubApi({ "POST /api/login": [401, { detail: "비밀번호가 올바르지 않습니다" }] });
  await logIn();

  expect((await screen.findByRole("alert")).textContent).toBe("비밀번호가 올바르지 않습니다");
  expect(screen.getByRole("button", { name: "로그인" })).toHaveProperty("disabled", false);
});

test("직원에게는 승인과 비품 등록이 보이지 않는다", async () => {
  stubApi(signedIn("member", "member", [LOAN]));
  await logIn();

  expect(await screen.findByText("승인 대기")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "승인" })).toBeNull();
  expect(screen.queryByRole("button", { name: "비품 등록" })).toBeNull();
});

test("관리자는 남의 신청만 처리할 수 있다", async () => {
  stubApi(signedIn("manager", "manager", [LOAN, { ...LOAN, id: 8, borrower: "manager" }]));
  await logIn();

  const own = (await screen.findByRole("cell", { name: "manager" })).closest("tr")!;
  const others = screen.getByRole("cell", { name: "member" }).closest("tr")!;
  expect(within(own).queryByRole("button", { name: "승인" })).toBeNull();
  expect(within(others).getByRole("button", { name: "승인" })).toBeTruthy();
});

test("사유를 적어야 반려할 수 있다", async () => {
  const fetchMock = stubApi({
    ...signedIn("manager", "manager", [LOAN]),
    "POST /api/loans/7/reject": [200, { ...LOAN, status: "rejected" }],
  });
  await logIn();

  const reject = await screen.findByRole("button", { name: "반려" });
  expect(reject).toHaveProperty("disabled", true);
  await userEvent.type(screen.getByLabelText("반려 사유"), "점검 중");
  await userEvent.click(reject);

  const call = fetchMock.mock.calls.find(([url]) => url === "/api/loans/7/reject");
  expect(call?.[1].body).toBe(JSON.stringify({ reason: "점검 중" }));
});

test("서버가 거절하면 이유를 보여준다", async () => {
  stubApi({
    ...signedIn("manager", "manager", [LOAN]),
    "POST /api/loans/7/approve": [409, { detail: "대여 가능한 수량이 부족합니다" }],
  });
  await logIn();
  await userEvent.click(await screen.findByRole("button", { name: "승인" }));

  expect((await screen.findByRole("alert")).textContent).toBe("대여 가능한 수량이 부족합니다");
});

test("로그인이 만료되면 로그인 화면으로 돌아간다", async () => {
  stubApi({
    ...signedIn("manager", "manager", [LOAN]),
    "POST /api/loans/7/approve": [401, { detail: "로그인이 필요합니다" }],
  });
  await logIn();
  await userEvent.click(await screen.findByRole("button", { name: "승인" }));

  expect(await screen.findByRole("button", { name: "로그인" })).toBeTruthy();
});

test("날짜는 서울 시간을 따른다", () => {
  const now = new Date("2026-03-10T15:00:00Z");

  expect(seoulDate(now)).toBe("2026-03-11");
  expect(seoulDate(now, 30)).toBe("2026-04-10");
});
