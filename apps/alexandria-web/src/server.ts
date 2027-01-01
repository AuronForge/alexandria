import http from "node:http";

const CORE_URL = process.env.ALEXANDRIA_CORE_URL ?? "http://127.0.0.1:4303";
const PORT = Number(process.env.PORT ?? 3087);

/**
 * Standalone BFF/Web gateway for Alexandria Web (Multi-Repo Ready).
 * Proxies /api, /mcp and /brand directly to alexandria-core without duplicating domain logic.
 */
const server = http.createServer(async (req, res) => {
  try {
    const targetUrl = new URL(req.url ?? "/", CORE_URL);
    const chunks: Buffer[] = [];
    for await (const chunk of req) chunks.push(chunk as Buffer);
    const body = chunks.length > 0 ? Buffer.concat(chunks) : undefined;

    const headers: Record<string, string> = {};
    if (req.headers["content-type"]) headers["content-type"] = String(req.headers["content-type"]);
    if (req.headers["authorization"]) headers["authorization"] = String(req.headers["authorization"]);
    if (req.headers["mcp-session-id"]) headers["mcp-session-id"] = String(req.headers["mcp-session-id"]);

    const upstream = await fetch(targetUrl, {
      method: req.method,
      headers,
      body: req.method === "GET" || req.method === "HEAD" ? undefined : body,
    });

    res.statusCode = upstream.status;
    upstream.headers.forEach((value, key) => {
      if (key.toLowerCase() !== "transfer-encoding") {
        res.setHeader(key, value);
      }
    });
    const out = Buffer.from(await upstream.arrayBuffer());
    res.end(out);
  } catch (err) {
    res.statusCode = 502;
    res.setHeader("content-type", "application/json; charset=utf-8");
    res.end(
      JSON.stringify({
        error: "alexandria-core indisponível",
        coreUrl: CORE_URL,
        detail: (err as Error).message,
      })
    );
  }
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`[alexandria-web] rodando em http://127.0.0.1:${PORT} -> core ${CORE_URL}`);
});
