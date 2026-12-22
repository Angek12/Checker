import { type FormEvent, useEffect, useRef, useState } from "react";
import { checkMessage, type Result, sendFeedback } from "./api";
import { ResultView } from "./ResultView";

const EXAMPLES = [
  { title: "Money sent by mistake", text: "Mwiriwe, nakoherereje 15,000 RWF kuri MoMo nibeshye. Nsubiza vuba kuri iyi nimero." },
  { title: "Account will be blocked", text: "Your MoMo account will be blocked today. Click http://example.com/verify and enter your PIN." },
  { title: "Job that asks you to receive money", text: "Work from home: receive money on your phone, send it to us and keep 10% of every transfer." },
  { title: "MoMo payment notice", text: "You have received 7000 RWF from NAME on your mobile money account. Your new balance: 9150 RWF. Financial Transaction Id: 00000000000." },
];

export function App() {
  const [message, setMessage] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const messageRef = useRef<HTMLTextAreaElement>(null);
  const resultRef = useRef<HTMLElement>(null);

  useEffect(() => {
    if (result) resultRef.current?.focus();
  }, [result]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      setResult(await checkMessage(message));
    } catch (problem) {
      setResult(null);
      setError(problem instanceof TypeError ? "No connection. Check your internet and try again." : (problem as Error).message);
    } finally {
      setBusy(false);
    }
  }

  function choose(text: string) {
    setMessage(text);
    setResult(null);
    setError("");
  }

  function tryExample(text: string) {
    choose(text);
    messageRef.current?.focus();
  }

  return (
    <>
      <header>
        <div className="bar">
          <strong>Scam SMS Checker</strong>
          <span>English and Kinyarwanda</span>
        </div>
      </header>
      <main>
        <form onSubmit={submit}>
          <h1>Check a message</h1>
          <p className="hint">Remove names, phone numbers and codes before you paste it.</p>
          <div className="field-label">
            <label htmlFor="message">
              Message<span className="required" aria-hidden="true">*</span>
            </label>
            <span>{message.length} / 1000</span>
          </div>
          <textarea
            id="message"
            ref={messageRef}
            rows={5}
            maxLength={1000}
            required
            value={message}
            onChange={(event) => choose(event.target.value)}
          />
          <button className="primary" disabled={busy || message.trim().length < 5}>
            {busy ? "Checking" : "Check message"}
          </button>
          {error && <p className="error" role="alert">{error}</p>}
        </form>
        {result && <ResultView key={result.id} ref={resultRef} result={result} onFeedback={sendFeedback} />}
        <section>
          <h2>Examples</h2>
          {EXAMPLES.map((example) => (
            <div className="row" key={example.title}>
              <div>
                <strong>{example.title}</strong>
                <p>{example.text}</p>
              </div>
              <button type="button" aria-label={`Try: ${example.title}`} onClick={() => tryExample(example.text)}>
                Try
              </button>
            </div>
          ))}
        </section>
      </main>
      <footer>
        <p>Messages are checked but not saved. The result can be wrong, so always confirm before you send money.</p>
        <p>
          Built by <a href="https://ange-kevine.vercel.app">Ange Kevine Uwayo</a>. <a href="/api/docs/">API documentation</a>
        </p>
      </footer>
    </>
  );
}
