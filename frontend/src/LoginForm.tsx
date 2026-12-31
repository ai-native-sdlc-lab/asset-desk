import { type FormEvent, useState } from "react";
import { ApiError, login, type Session } from "./api";

export function LoginForm({ onLogin }: { onLogin: (session: Session) => void }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      onLogin(await login(username, password));
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : "서버에 연결하지 못했습니다");
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit}>
      <label>
        사용자 이름
        <input
          value={username}
          onChange={(event) => setUsername(event.target.value)}
          autoComplete="username"
          required
        />
      </label>
      <label>
        비밀번호
        <input
          type="password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          autoComplete="current-password"
          required
        />
      </label>
      <button disabled={busy}>로그인</button>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
