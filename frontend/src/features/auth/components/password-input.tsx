"use client";
import { useState, type ComponentProps } from "react";
import { Eye, EyeOff } from "lucide-react";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";

export function PasswordInput({ id, label, description, error, ...props }: Omit<ComponentProps<"input">, "id" | "type"> & {
  id: string;
  label: string;
  description?: string;
  error?: string;
}) {
  const [visible, setVisible] = useState(false);
  return <Field id={id} label={label} description={description} error={error}>
    {({ id: fieldId, describedBy, invalid }) => <div className="relative">
      <Input {...props} id={fieldId} type={visible ? "text" : "password"} aria-describedby={describedBy} aria-invalid={invalid} className="pr-11" />
      <button type="button" onClick={() => setVisible((current) => !current)} aria-label={visible ? "Hide password" : "Show password"} className="absolute right-1 top-1 flex size-6 items-center justify-center rounded-md text-muted-foreground hover:bg-muted hover:text-foreground">
        {visible ? <EyeOff aria-hidden="true" className="size-4" /> : <Eye aria-hidden="true" className="size-4" />}
      </button>
    </div>}
  </Field>;
}