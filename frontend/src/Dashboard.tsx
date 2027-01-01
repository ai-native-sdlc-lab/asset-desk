import { useCallback, useEffect, useState } from "react";
import * as api from "./api";
import { ItemForm } from "./ItemForm";
import { LoanTable } from "./LoanTable";
import { RequestForm } from "./RequestForm";

interface Props {
  session: api.Session;
  onSessionEnd: () => void;
}

export function Dashboard({ session, onSessionEnd }: Props) {
  const { token, username, role } = session;
  const [items, setItems] = useState<api.Item[]>([]);
  const [loans, setLoans] = useState<api.Loan[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  /** 요청을 실행하고 목록을 새로 읽는다. 성공 여부를 돌려준다. */
  const run = useCallback(
    async (action?: () => Promise<unknown>): Promise<boolean> => {
      setBusy(true);
      setError("");
      try {
        await action?.();
        const [nextItems, nextLoans] = await Promise.all([
          api.listItems(token),
          api.listLoans(token),
        ]);
        setItems(nextItems);
        setLoans(nextLoans);
        return true;
      } catch (caught) {
        if (caught instanceof api.ApiError && caught.status === 401) onSessionEnd();
        else setError(caught instanceof api.ApiError ? caught.message : "서버에 연결하지 못했습니다");
        return false;
      } finally {
        setBusy(false);
      }
    },
    [token, onSessionEnd],
  );

  useEffect(() => {
    void run();
    // 로그인한 직후 한 번만 읽는다. onSessionEnd가 바뀌었다고 다시 읽지 않는다.
  }, [token]);

  async function endSession() {
    // 서버에 연결하지 못해도 화면에서는 로그아웃한다.
    await api.logout(token).catch(() => undefined);
    onSessionEnd();
  }

  return (
    <>
      <header>
        <span>
          {username} ({role === "manager" ? "관리자" : "직원"})
        </span>
        <button onClick={endSession}>로그아웃</button>
      </header>
      {error && <p role="alert">{error}</p>}

      <section aria-labelledby="items">
        <h2 id="items">비품</h2>
        <ul>
          {items.map((item) => (
            <li key={item.id}>
              {item.name}: {item.total_quantity}개 중 {item.available}개 대여 가능
            </li>
          ))}
        </ul>
        {role === "manager" && (
          <ItemForm
            busy={busy}
            onSubmit={(name, quantity) => run(() => api.createItem(token, name, quantity))}
          />
        )}
      </section>

      <section aria-labelledby="request">
        <h2 id="request">대여 신청</h2>
        <RequestForm
          items={items}
          busy={busy}
          onSubmit={(itemId, quantity, dueDate) =>
            run(() => api.requestLoan(token, itemId, quantity, dueDate))
          }
        />
      </section>

      <section aria-labelledby="loans">
        <h2 id="loans">대여 내역</h2>
        <LoanTable
          loans={loans}
          session={session}
          busy={busy}
          onApprove={(id) => run(() => api.approveLoan(token, id))}
          onReject={(id, reason) => run(() => api.rejectLoan(token, id, reason))}
          onReturn={(id) => run(() => api.returnLoan(token, id))}
          onExtend={(id, dueDate) => run(() => api.extendLoan(token, id, dueDate))}
        />
      </section>
    </>
  );
}
