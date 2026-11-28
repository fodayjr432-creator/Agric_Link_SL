const numberFormatter = new Intl.NumberFormat("en-SL", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

const dateTimeFormatter = new Intl.DateTimeFormat("en-GB", {
  day: "2-digit",
  month: "short",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "UTC",
});

export function formatSle(value: string | number): string {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? `SLE ${numberFormatter.format(parsed)}` : value.toString();
}

export function formatDateTime(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : `${dateTimeFormatter.format(date)} UTC`;
}

export function formatPercent(value: number): string {
  return `${new Intl.NumberFormat("en-SL", { maximumFractionDigits: 1 }).format(value)}%`;
}