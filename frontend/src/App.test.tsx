import { cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, test, vi } from "vitest";
import type { Loan, Role } from "./api";
import { App } from "./App";
import { seoulDate } from "./RequestForm";

type Reply = [status: number, body?: unknown];
/** 요청할 때마다 답이 달라야 하면 함수로 준다. */
type Answer = Reply | (() => Reply | Promise<Reply>);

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
function stubApi(answers: Record<string, Answer>) {
  const fetchMock = vi.fn(async (url: string, init: RequestInit) => {
    const answer = answers[`${init.method} ${url}`];
    if (!answer) throw new Error(`예상하지 못한 요청: ${init.method} ${url}`);
    const [status, body] = typeof answer === "function" ? await answer() : answer;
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
  vi.useRealTimers();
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

// --- 대여 기한 연장 ---

const ON_LOAN: Loan = { ...LOAN, status: "approved", extended: false };
const ONLY_ONCE = "한 번만 연장할 수 있습니다";

/** 오늘을 서울 날짜로 3월 10일에 고정한다. UTC로는 아직 9일이다. */
function fixToday() {
  vi.useFakeTimers({ toFake: ["Date"], now: new Date("2026-03-09T15:00:00Z") });
}

/** 연장하면 그다음에 읽는 목록부터 기한이 3월 25일로 바뀌는 서버. */
function stubExtendingApi(username: string, role: Role, loans: Loan[]) {
  let current = loans;
  const extend = (id: number): Reply => {
    current = current.map((loan) =>
      loan.id === id ? { ...loan, due_date: "2026-03-25", extended: true } : loan,
    );
    return [200, current.find((loan) => loan.id === id)];
  };
  return stubApi({
    ...signedIn(username, role, []),
    "GET /api/loans": () => [200, current],
    ...Object.fromEntries(loans.map(({ id }) => [`POST /api/loans/${id}/extend`, () => extend(id)])),
  });
}

function sentBodies(fetchMock: ReturnType<typeof stubApi>, url: string): unknown[] {
  return fetchMock.mock.calls
    .filter(([calledUrl]) => calledUrl === url)
    .map(([, init]) => JSON.parse(init.body as string));
}

async function findRow(itemName: string) {
  return within((await screen.findByRole("cell", { name: itemName })).closest("tr")!);
}

/** 요소가 들어 있는 행의 비품 이름. */
function itemNames(elements: HTMLElement[]) {
  return elements.map((element) => element.closest("tr")?.querySelector("td")?.textContent);
}

async function tabTo(element: HTMLElement) {
  for (let i = 0; i < 20 && document.activeElement !== element; i++) await userEvent.tab();
  expect(document.activeElement).toBe(element);
}

test("새 반납 기한은 기한 다음 날부터 30일 뒤까지이고 한 번뿐이라는 설명이 이어져 있다", async () => {
  fixToday();
  stubApi(signedIn("member", "member", [ON_LOAN]));
  await logIn();

  const input = await screen.findByLabelText("새 반납 기한");
  expect(input).toHaveProperty("type", "date");
  expect(input).toHaveProperty("min", "2026-03-21");
  expect(input).toHaveProperty("max", "2026-04-09");
  const description = document.getElementById(input.getAttribute("aria-describedby")!);
  expect(description?.textContent).toBe(ONLY_ONCE);
});

test("날짜를 골라 연장하면 새 기한과 연장함이 보이고 연장 입력이 사라진다", async () => {
  fixToday();
  const fetchMock = stubExtendingApi("member", "member", [ON_LOAN]);
  await logIn();

  const extend = await screen.findByRole("button", { name: "연장" });
  expect(extend).toHaveProperty("disabled", true);
  await userEvent.type(screen.getByLabelText("새 반납 기한"), "2026-03-25");
  expect(extend).toHaveProperty("disabled", false);
  await userEvent.click(extend);

  expect(await screen.findByRole("cell", { name: "2026-03-25 (연장함)" })).toBeTruthy();
  expect(sentBodies(fetchMock, "/api/loans/7/extend")).toEqual([{ due_date: "2026-03-25" }]);
  expect(screen.queryByLabelText("새 반납 기한")).toBeNull();
  expect(screen.queryByRole("button", { name: "연장" })).toBeNull();
  expect(screen.queryByText(ONLY_ONCE)).toBeNull();
});

test("키보드만으로 연장한다", async () => {
  fixToday();
  stubExtendingApi("member", "member", [
    { ...ON_LOAN, id: 7, item_name: "노트북" },
    { ...ON_LOAN, id: 8, item_name: "모니터" },
  ]);
  await logIn();

  const laptop = await findRow("노트북");
  await tabTo(laptop.getByLabelText("새 반납 기한"));
  await userEvent.keyboard("2026-03-25");
  await tabTo(laptop.getByRole("button", { name: "연장" }));
  await userEvent.keyboard("{Enter}");
  expect(await laptop.findByText("2026-03-25 (연장함)")).toBeTruthy();

  // 입력에서 바로 엔터를 눌러도 된다.
  const monitor = await findRow("모니터");
  await tabTo(monitor.getByLabelText("새 반납 기한"));
  await userEvent.keyboard("2026-03-25{Enter}");
  expect(await monitor.findByText("2026-03-25 (연장함)")).toBeTruthy();
});

test("관리자는 남의 대여도 연장한다", async () => {
  fixToday();
  stubExtendingApi("manager", "manager", [{ ...ON_LOAN, borrower: "member" }]);
  await logIn();

  await userEvent.type(await screen.findByLabelText("새 반납 기한"), "2026-03-25");
  await userEvent.click(screen.getByRole("button", { name: "연장" }));

  expect(await screen.findByRole("cell", { name: "2026-03-25 (연장함)" })).toBeTruthy();
});

test("기한이 오늘인 대여에도 연장 입력이 있다", async () => {
  fixToday();
  stubApi(signedIn("member", "member", [{ ...ON_LOAN, due_date: "2026-03-10" }]));
  await logIn();

  expect(await screen.findByLabelText("새 반납 기한")).toHaveProperty("min", "2026-03-11");
  expect(screen.getByRole("button", { name: "연장" })).toBeTruthy();
});

test("연장할 수 없는 대여에는 연장 입력과 안내가 없다", async () => {
  fixToday();
  const loans: Loan[] = [
    { ...ON_LOAN, item_name: "노트북" }, // 이것만 연장할 수 있다
    { ...LOAN, item_name: "모니터" },
    { ...LOAN, item_name: "태블릿", status: "rejected", reject_reason: "점검 중" },
    { ...LOAN, item_name: "카메라", status: "returned" },
    { ...ON_LOAN, item_name: "빔프로젝터", due_date: "2026-03-09", overdue: true },
    { ...ON_LOAN, item_name: "삼각대", extended: true },
    { ...ON_LOAN, item_name: "마이크", due_date: "2026-04-09" },
  ];
  stubApi(signedIn("member", "member", loans.map((loan, id) => ({ ...loan, id }))));
  await logIn();
  await findRow("마이크");

  expect(itemNames(screen.getAllByLabelText("새 반납 기한"))).toEqual(["노트북"]);
  expect(itemNames(screen.getAllByRole("button", { name: "연장" }))).toEqual(["노트북"]);
  expect(itemNames(screen.getAllByText(ONLY_ONCE))).toEqual(["노트북"]);
});

test("연장함은 연장한 대여에만 상태와 상관없이 보인다", async () => {
  fixToday();
  const loans: Loan[] = [
    { ...ON_LOAN, item_name: "노트북", extended: true },
    { ...ON_LOAN, item_name: "모니터", extended: true, due_date: "2026-03-09", overdue: true },
    { ...LOAN, item_name: "태블릿", extended: true, status: "returned" },
    { ...ON_LOAN, item_name: "카메라" },
    { ...LOAN, item_name: "마이크", status: "returned" },
  ];
  stubApi(signedIn("member", "member", loans.map((loan, id) => ({ ...loan, id }))));
  await logIn();
  await findRow("마이크");

  expect(itemNames(screen.getAllByText(/^2026-03-\d\d \(연장함\)$/))).toEqual([
    "노트북",
    "모니터",
    "태블릿",
  ]);
  expect(screen.getAllByText(/연장함/)).toHaveLength(3);
});

test("연장이 거절되면 서버의 이유가 보이고 고른 날짜가 남으며 목록을 다시 읽지 않는다", async () => {
  fixToday();
  const detail = "연체된 대여는 연장할 수 없습니다";
  const fetchMock = stubApi({
    ...signedIn("member", "member", [ON_LOAN]),
    "POST /api/loans/7/extend": [409, { detail }],
  });
  await logIn();
  await userEvent.type(await screen.findByLabelText("새 반납 기한"), "2026-03-25");
  fetchMock.mockClear();
  await userEvent.click(screen.getByRole("button", { name: "연장" }));

  expect((await screen.findByRole("alert")).textContent).toBe(detail);
  expect(fetchMock.mock.calls.map(([url]) => url)).toEqual(["/api/loans/7/extend"]);
  expect(screen.getByLabelText("새 반납 기한")).toHaveProperty("value", "2026-03-25");
  expect(screen.getByRole("cell", { name: "2026-03-20" })).toBeTruthy();
});

test("서버에 연결하지 못해도 고른 날짜가 남는다", async () => {
  fixToday();
  stubApi({
    ...signedIn("member", "member", [ON_LOAN]),
    "POST /api/loans/7/extend": () => {
      throw new TypeError("Failed to fetch");
    },
  });
  await logIn();
  await userEvent.type(await screen.findByLabelText("새 반납 기한"), "2026-03-25");
  await userEvent.click(screen.getByRole("button", { name: "연장" }));

  expect((await screen.findByRole("alert")).textContent).toBe("서버에 연결하지 못했습니다");
  expect(screen.getByLabelText("새 반납 기한")).toHaveProperty("value", "2026-03-25");
});

test("처리하는 동안에는 연장 버튼이 꺼져 두 번 눌러도 한 번만 보낸다", async () => {
  fixToday();
  let respond!: (reply: Reply) => void;
  const fetchMock = stubApi({
    ...signedIn("member", "member", [ON_LOAN]),
    "POST /api/loans/7/extend": () => new Promise((resolve) => (respond = resolve)),
  });
  await logIn();
  await userEvent.type(await screen.findByLabelText("새 반납 기한"), "2026-03-25");
  const extend = screen.getByRole("button", { name: "연장" });
  await userEvent.dblClick(extend);

  expect(extend).toHaveProperty("disabled", true);
  expect(sentBodies(fetchMock, "/api/loans/7/extend")).toHaveLength(1);
  respond([409, { detail: "이미 연장한 대여입니다" }]);
  await waitFor(() => expect(extend).toHaveProperty("disabled", false));
});
