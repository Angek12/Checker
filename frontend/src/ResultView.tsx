import { type ReactNode, type Ref, useState } from "react";
import type { Result, Signal } from "./api";

const HEADINGS = { high: "High risk", medium: "Be careful", low: "Low risk" };
const STRENGTH = { strong: "Strong sign", medium: "Medium sign", small: "Small sign" };

/** Python counts whole characters, so split with Array.from to keep emoji positions correct. */
function highlight(message: string, signals: Signal[]): ReactNode[] {
  const letters = Array.from(message);
  const marked = letters.map((_, i) => signals.some((s) => i >= s.start && i < s.end));
  const parts: ReactNode[] = [];
  let from = 0;
  for (let i = 1; i <= letters.length; i++) {
    if (i < letters.length && marked[i] === marked[from]) continue;
    const text = letters.slice(from, i).join("");
    parts.push(marked[from] ? <mark key={from}>{text}</mark> : text);
    from = i;
  }
  return parts;
}

function similarityText(percent: number) {
  if (percent >= 70) return "The wording is very close to scam messages the checker has learned from.";
  if (percent >= 40) return "The wording is partly similar to scam messages the checker has learned from.";
  return "The wording is closer to normal messages than to scams.";
}

function RiskBar({ score, level }: Pick<Result, "score" | "level">) {
  return (
    <div className="risk" role="img" aria-label={`${HEADINGS[level]}. Score ${score} on a scale from 0, low risk, to 100, high risk.`}>
      <div className="track">
        <span className="zone low" />
        <span className="zone medium" />
        <span className="zone high" />
        <span className="marker" style={{ left: `${score}%` }} />
      </div>
      <div className="scale">
        {(["low", "medium", "high"] as const).map((name) => (
          <span key={name} className={name === level ? "current" : ""}>{HEADINGS[name]}</span>
        ))}
      </div>
    </div>
  );
}

type Props = {
  result: Result;
  ref: Ref<HTMLElement>;
  onFeedback: (id: string, feedback: "correct" | "wrong") => Promise<unknown>;
};

export function ResultView({ result, ref, onFeedback }: Props) {
  const [note, setNote] = useState("");

  async function answer(feedback: "correct" | "wrong") {
    try {
      await onFeedback(result.id, feedback);
      setNote("Thank you. Your answer was saved.");
    } catch {
      setNote("Your answer was not saved. Please try again.");
    }
  }

  return (
    <section className={`result ${result.level}`} ref={ref} tabIndex={-1} aria-labelledby="result-title">
      <div className="verdict">
        <h2 id="result-title">{HEADINGS[result.level]}</h2>
        <span>{result.score} out of 100</span>
      </div>
      <p className="summary">{result.summary}</p>
      <RiskBar score={result.score} level={result.level} />

      <h3>Your message</h3>
      <p className="message">{highlight(result.message, result.signals)}</p>

      <h3>Why this result</h3>
      <dl>
        {result.signals.map((signal) => (
          <div key={signal.code}>
            <dt>
              {signal.title} <span className="tag">{STRENGTH[signal.strength]}</span>
            </dt>
            <dd>{signal.explanation}</dd>
          </div>
        ))}
        {result.reassuring.map((note) => (
          <div key={note.code}>
            <dt>
              {note.title} <span className="tag">Lowers the risk</span>
            </dt>
            <dd>{note.explanation}</dd>
          </div>
        ))}
        <div>
          <dt>Compared with known messages</dt>
          <dd>{similarityText(result.similarity)}</dd>
        </div>
      </dl>
      <h3>What to do</h3>
      <ul>{result.advice.map((line) => <li key={line}>{line}</li>)}</ul>
      <div className="feedback" aria-live="polite">
        {note || "Was this result right?"}
        {!note.startsWith("Thank") && (
          <>
            <button type="button" onClick={() => answer("correct")}>Yes</button>
            <button type="button" onClick={() => answer("wrong")}>No</button>
          </>
        )}
      </div>
    </section>
  );
}
