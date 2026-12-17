
const API_BASE_URL = (
  process.env.NEXT_PUBLIC_UTIS_API_URL || "http://localhost:8000"
).replace(/\/+$/, "");

const API_PREFIX = "/api/v1";
const DEFAULT_TIMEOUT_MS = 15000;

export class ApiError extends Error {
  status: number;
  details: unknown;

  constructor(
    message: string,
    status: number,
    details?: unknown
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.details = details;
  }
}

export interface ApiRequestOptions
  extends Omit<RequestInit, "body"> {
  body?: unknown;
  timeoutMs?: number;
}

function buildApiUrl(path: string): string {
  if (!path.startsWith("/")) {
    throw new Error("API path must start with /");
  }

  return `${API_BASE_URL}${API_PREFIX}${path}`;
}

async function readResponseBody(
  response: Response
): Promise<unknown> {
  const text = await response.text();

  if (!text) {
    return null;
  }

  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

export async function apiRequest<T>(
  path: string,
  options: ApiRequestOptions = {}
): Promise<T> {
  const {
    body,
    timeoutMs = DEFAULT_TIMEOUT_MS,
    headers,
    signal,
    ...requestOptions
  } = options;

  const controller = new AbortController();

  let timedOut = false;

  const timeout = setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, timeoutMs);

  const abortFromCaller = () => {
    controller.abort();
  };

  if (signal) {
    if (signal.aborted) {
      controller.abort();
    } else {
      signal.addEventListener("abort", abortFromCaller, {
        once: true,
      });
    }
  }

  try {
    const requestHeaders = new Headers(headers);

    if (body !== undefined && !requestHeaders.has("Content-Type")) {
      requestHeaders.set("Content-Type", "application/json");
    }

    requestHeaders.set("Accept", "application/json");

    const response = await fetch(buildApiUrl(path), {
      ...requestOptions,
      headers: requestHeaders,
      signal: controller.signal,
      body:
        body === undefined
          ? undefined
          : JSON.stringify(body),
    });

    const responseBody = await readResponseBody(response);

    if (!response.ok) {
      let message = `API request failed (${response.status})`;

      if (
        responseBody &&
        typeof responseBody === "object" &&
        "detail" in responseBody &&
        typeof responseBody.detail === "string"
      ) {
        message = responseBody.detail;
      } else if (
        responseBody &&
        typeof responseBody === "object" &&
        "message" in responseBody &&
        typeof responseBody.message === "string"
      ) {
        message = responseBody.message;
      }

      throw new ApiError(
        message,
        response.status,
        responseBody
      );
    }

    return responseBody as T;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }

    if (timedOut) {
      throw new ApiError(
        "The API request timed out. Please try again.",
        408
      );
    }

    if (signal?.aborted) {
      throw new ApiError(
        "The API request was cancelled.",
        0
      );
    }

    if (error instanceof Error && error.name === "AbortError") {
      throw new ApiError(
        "The API request was cancelled.",
        0
      );
    }

    throw new ApiError(
      "Unable to connect to the UTIS API. Check your connection and API configuration.",
      0,
      error
    );
  } finally {
    clearTimeout(timeout);

    signal?.removeEventListener(
      "abort",
      abortFromCaller
    );
  }
}

export interface HealthResponse {
  status: string;
  [key: string]: unknown;
}

export async function getApiHealth(): Promise<HealthResponse> {
  return apiRequest<HealthResponse>("/health", {
    method: "GET",
  });
}

export function getApiBaseUrl(): string {
  return API_BASE_URL;
  }
  
