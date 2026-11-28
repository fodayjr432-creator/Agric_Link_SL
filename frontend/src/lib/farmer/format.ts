export { formatSle, formatDateTime, formatPercent } from "@/lib/admin/format";

export function formatQuantity(value: string | number, unit: string): string {
  const parsed = Number(value);
  if (!Number.isFinite(parsed)) return `${value} ${unit}`;
  return `${parsed.toString()} ${unit}`;
}
