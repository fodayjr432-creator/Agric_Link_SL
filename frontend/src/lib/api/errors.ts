export type ApiErrorPayload = { error?: string; detail?: string; [key: string]: unknown };
export class ApiError extends Error {
  constructor(public readonly status: number, message: string, public readonly payload?: unknown) {
    super(message);
    this.name = "ApiError";
  }
}
export function messageFromPayload(payload: unknown, fallback = "The request could not be completed."): string {
  if (!payload || typeof payload !== "object") return fallback;
  const candidate = payload as ApiErrorPayload;
  if (typeof candidate.error === "string") return candidate.error;
  if (typeof candidate.detail === "string") return candidate.detail;
  const nonField = candidate.non_field_errors;
  if (Array.isArray(nonField) && typeof nonField[0] === "string") return nonField[0];
  return fallback;
}
export function toApiError(status: number, payload: unknown): ApiError {
  return new ApiError(status, messageFromPayload(payload), payload);
}
export function fieldErrorsFromPayload(payload: unknown): Record<string, string> {
  if (!payload || typeof payload !== "object" || Array.isArray(payload)) return {};
  const fields: Record<string, string> = {};
  const addField = (key: string, value: unknown) => {
    if (key === "error" || key === "detail" || key === "non_field_errors" || key === "fields") return;
    if (typeof value === "string" && value.trim()) fields[key] = value;
    else if (Array.isArray(value) && typeof value[0] === "string" && value[0].trim()) fields[key] = value[0];
  };
  for (const [key, value] of Object.entries(payload as Record<string, unknown>)) {
    if (key === "fields" && value && typeof value === "object" && !Array.isArray(value)) {
      for (const [nestedKey, nestedValue] of Object.entries(value as Record<string, unknown>)) addField(nestedKey, nestedValue);
    } else {
      addField(key, value);
    }
  }
  return fields;
}
