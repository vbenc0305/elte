import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";
import { readFile } from "node:fs/promises";
import { generateAnswers, isValidRequest, parseModels } from "./server/gemini.js";

// Dev/preview middleware: POST /api/generate-exam -> Gemini. The key stays on the server.
function geminiApi(env) {
  const handler = async (req, res, next) => {
    if (req.url !== "/api/generate-exam") return next();
    const send = (status, payload) => {
      res.statusCode = status;
      res.setHeader("Content-Type", "application/json");
      res.end(JSON.stringify(payload));
    };
    if (req.method !== "POST") return send(405, { error: "Use POST" });
    try {
      let raw = "";
      for await (const chunk of req) {
        raw += chunk;
        if (raw.length > 200_000) return send(413, { error: "Request too large" });
      }
      const body = JSON.parse(raw || "{}");
      if (!isValidRequest(body)) return send(400, { error: "Invalid request" });
      const notes = await readFile("course-notes.md", "utf8").catch(() => "");
      const { answers, model } = await generateAnswers({
        questions: body.questions,
        apiKey: env.GEMINI_API_KEY,
        models: parseModels(env),
        notes,
      });
      send(200, { answers, model });
    } catch (e) {
      send(e.status ?? 500, { error: e.message });
    }
  };
  return {
    name: "gemini-api",
    configureServer(server) { server.middlewares.use(handler); },
    configurePreviewServer(server) { server.middlewares.use(handler); },
  };
}

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), ""); // includes non-VITE_ vars, never sent to the client
  return { plugins: [react(), geminiApi(env)] };
});
