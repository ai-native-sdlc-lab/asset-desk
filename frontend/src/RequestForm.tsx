import { type FormEvent, useState } from "react";
import type { Item } from "./api";

interface Props {
  items: Item[];
  busy: boolean;
  onSubmit: (itemId: number, quantity: number, dueDate: string) => Promise<boolean>;
}

/** 신청과 연장의 반납 기한 한도. 서버의 MAX_LOAN_DAYS와 같아야 한다. */
export const MAX_LOAN_DAYS = 30;

/** 서버와 같은 기준인 서울 날짜를 YYYY-MM-DD로 돌려준다. */
export function seoulDate(now: Date, addDays = 0): string {
  const shifted = new Date(now.getTime() + addDays * 24 * 60 * 60 * 1000);
  return new Intl.DateTimeFormat("sv-SE", { timeZone: "Asia/Seoul" }).format(shifted);
}

export function RequestForm({ items, busy, onSubmit }: Props) {
  const [itemId, setItemId] = useState("");
  const [quantity, setQuantity] = useState("1");
  const [dueDate, setDueDate] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (await onSubmit(Number(itemId), Number(quantity), dueDate)) {
      setItemId("");
      setQuantity("1");
      setDueDate("");
    }
  }

  return (
    <form onSubmit={submit}>
      <label>
        비품
        <select value={itemId} onChange={(event) => setItemId(event.target.value)} required>
          <option value="">선택하세요</option>
          {items.map((item) => (
            <option key={item.id} value={item.id} disabled={item.available === 0}>
              {item.name}
            </option>
          ))}
        </select>
      </label>
      <label>
        수량
        <input
          type="number"
          min={1}
          max={5}
          value={quantity}
          onChange={(event) => setQuantity(event.target.value)}
          required
        />
      </label>
      <label>
        반납 기한
        <input
          type="date"
          min={seoulDate(new Date())}
          max={seoulDate(new Date(), MAX_LOAN_DAYS)}
          value={dueDate}
          onChange={(event) => setDueDate(event.target.value)}
          required
        />
      </label>
      <button disabled={busy}>신청</button>
    </form>
  );
}
