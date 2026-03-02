export interface Env {
  CONTENT_ORIGIN: string;
  SITE_BASE_URL: string;
  API_VERSION?: string;
  API_KEYS?: string;
  ANON_LIMIT_PER_MINUTE?: string;
  API_KEY_LIMIT_PER_MINUTE?: string;
  REFILL_WINDOW_SECONDS?: string;
  BOT_SCORE_MIN?: string;
  ENABLE_BOT_SCORE_BLOCK?: string;
  ADMIN_TOKEN?: string;
  CACHE_TTL_HOT_SECONDS?: string;
  CACHE_TTL_CONTENT_SECONDS?: string;
  CACHE_TTL_FEED_SECONDS?: string;
  RATE_LIMIT_KV?: KVNamespace;
}

type Section = {
  id: string;
  title: string;
  title_en: string;
  title_zh: string;
  theme: string;
  subsection_ids: string[];
  status: "draft" | "published" | "closed";
  updated_at: string;
  canonical_url: string;
};

type ContentItem = {
  id: string;
  section_id: string;
  title: string;
  title_en: string;
  title_zh: string;
  audience_angle: string;
  summary_en: string;
  summary_zh: string;
  key_points: string[];
  claims: string[];
  claim_confidence: Array<{
    claim: string;
    confidence: number;
    rationale: string;
  }>;
  actions: string[];
  western_parallels: Array<{
    source: string;
    concept: string;
    why_it_maps: string;
  }>;
  tags: string[];
  risk_notes?: string[];
  human_assets: {
    article_url: string;
    video_url: string;
    short_urls: string[];
  };
  agent_meta: {
    version: string;
    updated_at: string;
    language: string[];
    access_tier: "open" | "gated" | "private";
  };
  status: "draft" | "published" | "closed";
  canonical_url: string;
};

type FeedItem = {
  id: string;
  content_id: string;
  section_id?: string;
  type: "article" | "video" | "short" | "update";
  published_at: string;
  url: string;
  language_priority?: "en-first" | "zh-first";
};

type RateLimitResult = {
  allowed: boolean;
  limit: number;
  remaining: number;
  retryAfter: number;
};

const jsonHeaders = {
  "content-type": "application/json; charset=utf-8",
};

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    const start = Date.now();
    const url = new URL(request.url);
    const route = `${request.method} ${url.pathname}`;

    if (request.method === "OPTIONS") {
      return new Response(null, {
        status: 204,
        headers: corsHeaders(),
      });
    }

    const botPolicy = validateBotPolicy(request, env);
    if (!botPolicy.allowed) {
      return withCors(
        errorResponse(403, "bot_blocked", botPolicy.reason),
      );
    }

    const authResult = authenticate(request, env);
    if (!authResult.ok) {
      return withCors(errorResponse(401, "invalid_api_key", authResult.message));
    }

    const limit = await applyRateLimit(request, env, authResult.identity, authResult.tier);
    if (!limit.allowed) {
      return withCors(
        errorResponse(429, "rate_limited", "Too many requests.", {
          retry_after: limit.retryAfter,
        }),
        {
          "retry-after": String(limit.retryAfter),
          "x-ratelimit-limit": String(limit.limit),
          "x-ratelimit-remaining": String(limit.remaining),
        },
      );
    }

    let response: Response;

    try {
      if (url.pathname === "/v1/health" && request.method === "GET") {
        response = withCors(jsonResponse(200, {
          status: "ok",
          version: env.API_VERSION ?? "1.1.0",
          updated_at: new Date().toISOString(),
        }));
      } else if (url.pathname === "/v1/sections" && request.method === "GET") {
        response = await cachedJson(request, env, ttlHot(env), async () => {
          const sections = await fetchOriginJson<Section[]>(env, "data/sections.json");
          return successPayload(env, sections);
        });
      } else if (url.pathname.startsWith("/v1/sections/") && request.method === "GET") {
        const sectionId = decodeURIComponent(url.pathname.replace("/v1/sections/", ""));
        response = await cachedJson(request, env, ttlContent(env), async () => {
          const [sections, content] = await Promise.all([
            fetchOriginJson<Section[]>(env, "data/sections.json"),
            fetchOriginJson<ContentItem[]>(env, "data/content.json"),
          ]);
          const section = sections.find((s) => s.id === sectionId);
          if (!section) {
            return errorResponse(404, "not_found", `Section ${sectionId} not found.`);
          }
          const subsectionDetails = content.filter((item) => item.section_id === sectionId);
          return jsonResponse(200, {
            version: env.API_VERSION ?? "1.1.0",
            updated_at: new Date().toISOString(),
            data: {
              ...section,
              subsection_details: subsectionDetails,
            },
          });
        });
      } else if (url.pathname === "/v1/content" && request.method === "GET") {
        const sectionId = url.searchParams.get("section_id");
        const q = url.searchParams.get("q")?.trim().toLowerCase();
        const lang = url.searchParams.get("lang");
        const limitValue = parseInt(url.searchParams.get("limit") ?? "50", 10);
        const max = Number.isNaN(limitValue) ? 50 : Math.min(Math.max(limitValue, 1), 100);

        response = await cachedJson(request, env, ttlHot(env), async () => {
          let items = await fetchOriginJson<ContentItem[]>(env, "data/content.json");

          if (sectionId) {
            items = items.filter((item) => item.section_id === sectionId);
          }
          if (lang) {
            items = items.filter((item) => item.agent_meta.language.includes(lang));
          }
          if (q) {
            items = items.filter((item) => {
              const haystack = [
                item.title,
                item.title_en,
                item.title_zh,
                item.summary_en,
                item.summary_zh,
                item.audience_angle,
                item.key_points.join(" "),
                item.claims.join(" "),
                item.actions.join(" "),
                item.tags.join(" "),
              ].join(" ").toLowerCase();
              return haystack.includes(q);
            });
          }

          return successPayload(env, items.slice(0, max));
        });
      } else if (url.pathname.startsWith("/v1/content/") && request.method === "GET") {
        const contentId = decodeURIComponent(url.pathname.replace("/v1/content/", ""));
        const lang = url.searchParams.get("lang");

        response = await cachedJson(request, env, ttlContent(env), async () => {
          const content = await fetchOriginJson<ContentItem[]>(env, "data/content.json");
          const found = content.find((item) => item.id === contentId);
          if (!found) {
            return errorResponse(404, "not_found", `Content ${contentId} not found.`);
          }

          if (lang && !found.agent_meta.language.includes(lang)) {
            return errorResponse(404, "not_found", `Content ${contentId} not available for lang=${lang}.`);
          }

          return successPayload(env, found);
        });
      } else if (url.pathname === "/v1/feed" && request.method === "GET") {
        const type = url.searchParams.get("type");
        const limitParam = parseInt(url.searchParams.get("limit") ?? "30", 10);
        const max = Number.isNaN(limitParam) ? 30 : Math.min(Math.max(limitParam, 1), 200);

        response = await cachedJson(request, env, ttlFeed(env), async () => {
          let feed = await fetchOriginJson<FeedItem[]>(env, "data/feed.json");
          if (type) {
            feed = feed.filter((item) => item.type === type);
          }
          feed.sort((a, b) => b.published_at.localeCompare(a.published_at));
          return successPayload(env, feed.slice(0, max));
        });
      } else if (url.pathname === "/v1/llms" && request.method === "GET") {
        response = await cachedJson(request, env, ttlContent(env), async () => {
          const base = env.SITE_BASE_URL.replace(/\/$/, "");
          return successPayload(env, {
            llms_txt: `${base}/llms.txt`,
            llms_full_txt: `${base}/llms-full.txt`,
            sitemap_xml: `${base}/sitemap.xml`,
            robots_txt: `${base}/robots.txt`,
            usage_policy: `${base}/docs/agent-access-policy.html`,
          });
        });
      } else if (url.pathname === "/v1/admin/purge" && request.method === "POST") {
        const token = request.headers.get("authorization")?.replace(/^Bearer\s+/i, "");
        if (!env.ADMIN_TOKEN || token !== env.ADMIN_TOKEN) {
          response = withCors(errorResponse(401, "unauthorized", "Invalid admin token."));
        } else {
          response = withCors(jsonResponse(200, {
            status: "accepted",
            note: "Cloudflare cache purge must be triggered via API automation in deployment pipeline.",
          }));
        }
      } else {
        response = withCors(errorResponse(404, "not_found", "Route not found."));
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unexpected error";
      response = withCors(errorResponse(500, "internal_error", message));
    }

    const durationMs = Date.now() - start;
    const finalResp = withRateLimitHeaders(response, limit);

    ctx.waitUntil(
      logRequest(request, url.pathname, authResult.identity, authResult.tier, finalResp.status, durationMs),
    );

    return finalResp;
  },
};

function authenticate(request: Request, env: Env): { ok: true; tier: "anonymous" | "api_key"; identity: string } | { ok: false; message: string } {
  const ip = request.headers.get("cf-connecting-ip") ?? "unknown";
  const apiKey = request.headers.get("x-api-key")?.trim();

  if (!apiKey) {
    return { ok: true, tier: "anonymous", identity: `ip:${ip}` };
  }

  const keys = (env.API_KEYS ?? "").split(",").map((k) => k.trim()).filter(Boolean);
  if (keys.length === 0) {
    return { ok: false, message: "API keys are not configured on the server." };
  }

  if (!keys.includes(apiKey)) {
    return { ok: false, message: "Provided API key is not valid." };
  }

  return { ok: true, tier: "api_key", identity: `key:${apiKey}` };
}

function validateBotPolicy(request: Request, env: Env): { allowed: true } | { allowed: false; reason: string } {
  const enabled = (env.ENABLE_BOT_SCORE_BLOCK ?? "true").toLowerCase() === "true";
  if (!enabled) {
    return { allowed: true };
  }

  const threshold = parseInt(env.BOT_SCORE_MIN ?? "20", 10);
  const cf = request.cf as Record<string, unknown> | undefined;
  const bot = (cf?.botManagement as { score?: number; verifiedBot?: boolean } | undefined) ?? undefined;

  if (!bot || bot.score === undefined) {
    return { allowed: true };
  }

  if (bot.verifiedBot) {
    return { allowed: true };
  }

  if (bot.score < threshold) {
    return { allowed: false, reason: `Bot score ${bot.score} below threshold ${threshold}.` };
  }

  return { allowed: true };
}

async function applyRateLimit(
  request: Request,
  env: Env,
  identity: string,
  tier: "anonymous" | "api_key",
): Promise<RateLimitResult> {
  const kv = env.RATE_LIMIT_KV;
  const limit = tier === "api_key"
    ? parseInt(env.API_KEY_LIMIT_PER_MINUTE ?? "600", 10)
    : parseInt(env.ANON_LIMIT_PER_MINUTE ?? "60", 10);

  if (!kv) {
    return { allowed: true, limit, remaining: limit - 1, retryAfter: 0 };
  }

  const windowSeconds = parseInt(env.REFILL_WINDOW_SECONDS ?? "10", 10);
  const refillPerWindow = Math.max(1, Math.floor(limit / (60 / windowSeconds)));
  const now = Date.now();
  const key = `rl:${identity}`;

  const currentRaw = await kv.get(key);
  let tokens = limit;
  let lastRefillMs = now;

  if (currentRaw) {
    try {
      const parsed = JSON.parse(currentRaw) as { tokens: number; last_refill_ms: number };
      tokens = parsed.tokens;
      lastRefillMs = parsed.last_refill_ms;
    } catch {
      tokens = limit;
      lastRefillMs = now;
    }
  }

  const elapsedMs = now - lastRefillMs;
  const elapsedWindows = Math.floor(elapsedMs / (windowSeconds * 1000));
  if (elapsedWindows > 0) {
    tokens = Math.min(limit, tokens + elapsedWindows * refillPerWindow);
    lastRefillMs = lastRefillMs + elapsedWindows * windowSeconds * 1000;
  }

  if (tokens <= 0) {
    const retryAfter = windowSeconds;
    await kv.put(
      key,
      JSON.stringify({ tokens: 0, last_refill_ms: lastRefillMs }),
      { expirationTtl: 120 },
    );
    return {
      allowed: false,
      limit,
      remaining: 0,
      retryAfter,
    };
  }

  tokens -= 1;
  await kv.put(
    key,
    JSON.stringify({ tokens, last_refill_ms: lastRefillMs }),
    { expirationTtl: 120 },
  );

  return {
    allowed: true,
    limit,
    remaining: tokens,
    retryAfter: 0,
  };
}

async function cachedJson(
  request: Request,
  env: Env,
  ttl: number,
  compute: () => Promise<Response>,
): Promise<Response> {
  if (request.method !== "GET") {
    return compute();
  }

  const cache = caches.default;
  const cacheKey = new Request(request.url, request);
  const cached = await cache.match(cacheKey);
  if (cached) {
    return withCors(cached);
  }

  const response = await compute();
  const headers = new Headers(response.headers);
  headers.set("cache-control", `public, max-age=${ttl}`);

  const cachable = new Response(response.body, {
    status: response.status,
    headers,
  });

  if (response.status >= 200 && response.status < 300) {
    await cache.put(cacheKey, cachable.clone());
  }

  return withCors(cachable);
}

function successPayload(env: Env, data: unknown): Response {
  return jsonResponse(200, {
    version: env.API_VERSION ?? "1.1.0",
    updated_at: new Date().toISOString(),
    data,
  });
}

async function fetchOriginJson<T>(env: Env, path: string): Promise<T> {
  const base = env.CONTENT_ORIGIN.replace(/\/$/, "");
  const url = `${base}/${path}`;
  const response = await fetch(url, {
    headers: {
      "accept": "application/json",
      "user-agent": "dual-audience-content-worker/1.0",
    },
  });

  if (!response.ok) {
    throw new Error(`Origin fetch failed (${response.status}): ${url}`);
  }

  return response.json<T>();
}

function jsonResponse(status: number, payload: unknown): Response {
  return new Response(JSON.stringify(payload, null, 2), {
    status,
    headers: { ...jsonHeaders },
  });
}

function errorResponse(status: number, code: string, message: string, details?: unknown): Response {
  return jsonResponse(status, {
    error: {
      code,
      message,
      details,
    },
  });
}

function withRateLimitHeaders(response: Response, limit: RateLimitResult): Response {
  const headers = new Headers(response.headers);
  headers.set("x-ratelimit-limit", String(limit.limit));
  headers.set("x-ratelimit-remaining", String(limit.remaining));
  if (!headers.has("retry-after")) {
    headers.set("retry-after", String(limit.retryAfter));
  }
  return new Response(response.body, {
    status: response.status,
    headers,
  });
}

function withCors(response: Response, extraHeaders?: Record<string, string>): Response {
  const headers = new Headers(response.headers);
  const cors = corsHeaders();
  for (const [key, value] of Object.entries(cors)) {
    headers.set(key, value);
  }
  if (extraHeaders) {
    for (const [key, value] of Object.entries(extraHeaders)) {
      headers.set(key, value);
    }
  }
  return new Response(response.body, {
    status: response.status,
    headers,
  });
}

function corsHeaders(): Record<string, string> {
  return {
    "access-control-allow-origin": "*",
    "access-control-allow-methods": "GET,POST,OPTIONS",
    "access-control-allow-headers": "content-type,x-api-key,authorization",
  };
}

function ttlHot(env: Env): number {
  return parseInt(env.CACHE_TTL_HOT_SECONDS ?? "300", 10);
}

function ttlContent(env: Env): number {
  return parseInt(env.CACHE_TTL_CONTENT_SECONDS ?? "3600", 10);
}

function ttlFeed(env: Env): number {
  return parseInt(env.CACHE_TTL_FEED_SECONDS ?? "120", 10);
}

async function logRequest(
  request: Request,
  route: string,
  identity: string,
  tier: "anonymous" | "api_key",
  status: number,
  latencyMs: number,
): Promise<void> {
  const ip = request.headers.get("cf-connecting-ip") ?? "unknown";
  const log = {
    ts: new Date().toISOString(),
    route,
    method: request.method,
    status,
    tier,
    identity,
    ip,
    latency_ms: latencyMs,
    user_agent: request.headers.get("user-agent") ?? "",
  };
  console.log(JSON.stringify(log));
}
