import type { ReactNode } from "react";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { EmptyState } from "./empty-state";
export type DataColumn<Row> = { key: string; header: string; render: (row: Row) => ReactNode; className?: string };
export function DataTable<Row>({ columns, rows, rowKey, emptyTitle = "Nothing to show yet", emptyDescription = "When records are available, they will appear here." }: {
  columns: DataColumn<Row>[]; rows: Row[]; rowKey: (row: Row) => string; emptyTitle?: string; emptyDescription?: string;
}) {
  if (!rows.length) return <EmptyState title={emptyTitle} description={emptyDescription} />;
  return <div className="w-full overflow-x-auto rounded-xl border bg-white"><Table>
    <TableHeader><TableRow>{columns.map((column) => <TableHead className={column.className} key={column.key}>{column.header}</TableHead>)}</TableRow></TableHeader>
    <TableBody>{rows.map((row) => <TableRow key={rowKey(row)}>{columns.map((column) => <TableCell className={column.className} key={column.key}>{column.render(row)}</TableCell>)}</TableRow>)}</TableBody>
  </Table></div>;
}
