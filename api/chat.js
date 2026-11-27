// ИИ-консультант manipuliator.kz. Ключ: Vercel → Settings → Environment Variables → ANTHROPIC_API_KEY.
// Без ключа сайт отвечает встроенным автоответчиком (кнопка чата работает всегда).
import { SYSTEM } from "./_kb.js";

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ error: "method" });
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) return res.status(503).json({ error: "no key" });
  let body = req.body;
  if (typeof body === "string") { try { body = JSON.parse(body); } catch { body = {}; } }
  const msgs = Array.isArray(body && body.messages) ? body.messages : [];
  const messages = msgs.slice(-10)
    .filter(m => m && (m.role === "user" || m.role === "assistant") && typeof m.content === "string")
    .map(m => ({ role: m.role, content: m.content.slice(0, 1000) }));
  while (messages.length && messages[0].role !== "user") messages.shift();
  if (!messages.length) return res.status(400).json({ error: "empty" });
  try {
    const r = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01" },
      body: JSON.stringify({ model: process.env.CHAT_MODEL || "claude-haiku-5-5", max_tokens: 400, system: SYSTEM, messages }),
    });
    if (!r.ok) return res.status(502).json({ error: "upstream" });
    const j = await r.json();
    const reply = (j.content || []).filter(c => c.type === "text").map(c => c.text).join("\n").trim();
    if (!reply) return res.status(502).json({ error: "empty reply" });
    return res.status(200).json({ reply });
  } catch (e) {
    return res.status(502).json({ error: "fail" });
  }
}
