import { useState } from "react";
import type { Loan, LoanStatus, Session } from "./api";

const STATUS_LABEL: Record<LoanStatus, string> = {
  requested: "승인 대기",
  approved: "대여 중",
  rejected: "반려",
  returned: "반납 완료",
};

interface Props {
  loans: Loan[];
  session: Session;
  busy: boolean;
  onApprove: (id: number) => Promise<boolean>;
  onReject: (id: number, reason: string) => Promise<boolean>;
  onReturn: (id: number) => Promise<boolean>;
}

export function LoanTable({ loans, session, busy, onApprove, onReject, onReturn }: Props) {
  if (loans.length === 0) return <p>대여 내역이 없습니다</p>;

  return (
    <table>
      <thead>
        <tr>
          <th>비품</th>
          <th>신청자</th>
          <th>수량</th>
          <th>반납 기한</th>
          <th>상태</th>
          <th>처리</th>
        </tr>
      </thead>
      <tbody>
        {loans.map((loan) => (
          <tr key={loan.id}>
            <td>{loan.item_name}</td>
            <td>{loan.borrower}</td>
            <td>{loan.quantity}</td>
            <td>{loan.due_date}</td>
            <td>
              {loan.overdue ? "연체" : STATUS_LABEL[loan.status]}
              {loan.reject_reason && `: ${loan.reject_reason}`}
            </td>
            <td>
              {/* 화면은 버튼만 감춘다. 권한은 서버가 검사한다. */}
              {loan.status === "requested" &&
                session.role === "manager" &&
                loan.borrower !== session.username && (
                  <Decision
                    busy={busy}
                    onApprove={() => onApprove(loan.id)}
                    onReject={(reason) => onReject(loan.id, reason)}
                  />
                )}
              {loan.status === "approved" && (
                <button disabled={busy} onClick={() => onReturn(loan.id)}>
                  반납
                </button>
              )}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

interface DecisionProps {
  busy: boolean;
  onApprove: () => void;
  onReject: (reason: string) => void;
}

function Decision({ busy, onApprove, onReject }: DecisionProps) {
  const [reason, setReason] = useState("");

  return (
    <>
      <button disabled={busy} onClick={onApprove}>
        승인
      </button>
      <input
        aria-label="반려 사유"
        placeholder="반려 사유"
        maxLength={200}
        value={reason}
        onChange={(event) => setReason(event.target.value)}
      />
      <button disabled={busy || reason.trim() === ""} onClick={() => onReject(reason)}>
        반려
      </button>
    </>
  );
}
