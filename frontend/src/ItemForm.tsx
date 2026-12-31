import { type FormEvent, useState } from "react";

interface Props {
  busy: boolean;
  onSubmit: (name: string, quantity: number) => Promise<boolean>;
}

export function ItemForm({ busy, onSubmit }: Props) {
  const [name, setName] = useState("");
  const [quantity, setQuantity] = useState("1");

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (await onSubmit(name, Number(quantity))) {
      setName("");
      setQuantity("1");
    }
  }

  return (
    <form onSubmit={submit}>
      <label>
        비품 이름
        <input
          value={name}
          onChange={(event) => setName(event.target.value)}
          maxLength={100}
          required
        />
      </label>
      <label>
        보유 수량
        <input
          type="number"
          min={1}
          max={1000}
          value={quantity}
          onChange={(event) => setQuantity(event.target.value)}
          required
        />
      </label>
      <button disabled={busy}>비품 등록</button>
    </form>
  );
}
