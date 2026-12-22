export type Note = { code: string; title: string; explanation: string };
export type Signal = Note & { strength: "small" | "medium" | "strong"; start: number; end: number };
export type Result = {
  id: string;
  message: string;
  score: number;
  level: "low" | "medium" | "high";
  summary: string;
  similarity: number;
  signals: Signal[];
  reassuring: Note[];
  advice: string[];
};

async function post(path: string, body: object): Promise<Response> {
  const response = await fetch(`/api/v1/${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (response.status === 429) throw new Error("Too many checks. Please wait a minute and try again.");
  if (response.status === 400) throw new Error("Paste a message between 5 and 1,000 characters long.");
  if (!response.ok) throw new Error("The checker is not responding. Please try again.");
  return response;
}

export const checkMessage = async (message: string): Promise<Result> =>
  (await post("checks/", { message })).json();

export const sendFeedback = (id: string, feedback: "correct" | "wrong") =>
  post(`checks/${id}/feedback/`, { feedback });
