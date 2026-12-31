import { useState } from "react";
import type { Session } from "./api";
import { Dashboard } from "./Dashboard";
import { LoginForm } from "./LoginForm";

export function App() {
  // 토큰은 메모리에만 둔다. 새로고침하면 다시 로그인한다.
  const [session, setSession] = useState<Session | null>(null);

  return (
    <main>
      <h1>비품 대여</h1>
      {session ? (
        <Dashboard session={session} onSessionEnd={() => setSession(null)} />
      ) : (
        <LoginForm onLogin={setSession} />
      )}
    </main>
  );
}
