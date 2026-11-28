"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/shared/field";
import { Textarea } from "@/components/ui/textarea";
import { ApiError, fieldErrorsFromPayload } from "@/lib/api/errors";
import { adminApi } from "@/lib/admin/api";
import { notificationSchema, type NotificationForm } from "@/lib/admin/validation";
import type { AdminUser } from "@/lib/admin/types";

export function NotificationForm({ users, onSent }: { users: AdminUser[]; onSent: () => void }) {
  const [rootError, setRootError] = useState<string | null>(null);
  const form = useForm<NotificationForm>({
    resolver: zodResolver(notificationSchema),
    defaultValues: { user_id: "", message: "", notification_type: "info" },
  });
  const isSubmitting = form.formState.isSubmitting;

  async function onSubmit(values: NotificationForm) {
    if (isSubmitting) return;
    setRootError(null);
    try {
      await adminApi.sendNotification(values);
      form.reset({ user_id: "", message: "", notification_type: "info" });
      onSent();
    } catch (error) {
      if (error instanceof ApiError) {
        const fields = fieldErrorsFromPayload(error.payload);
        for (const [name, message] of Object.entries(fields)) {
          form.setError(name as keyof NotificationForm, { message });
        }
        setRootError(Object.keys(fields).length ? "Please correct the highlighted fields." : error.message);
      } else {
        setRootError("Unable to send this notification.");
      }
    }
  }

  return <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4" noValidate>
    {rootError && <Alert variant="destructive"><AlertTitle>Unable to send notification</AlertTitle><AlertDescription>{rootError}</AlertDescription></Alert>}
    <Field id="user_id" label="Recipient" error={form.formState.errors.user_id?.message}>
      {({ id, describedBy, invalid }) => <select {...form.register("user_id")} id={id} aria-describedby={describedBy} aria-invalid={invalid} className="h-8 w-full rounded-lg border border-input bg-transparent px-2.5 py-1 text-base outline-none transition-colors focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 md:text-sm">
        <option value="">Select a registered user</option>
        {users.map((user) => <option key={user.id} value={user.id}>{user.username} — {user.full_name || user.email}</option>)}
      </select>}
    </Field>
    <Field id="notification_type" label="Type" error={form.formState.errors.notification_type?.message}>
      {({ id, describedBy, invalid }) => <select {...form.register("notification_type")} id={id} aria-describedby={describedBy} aria-invalid={invalid} className="h-8 w-full rounded-lg border border-input bg-transparent px-2.5 py-1 text-base outline-none transition-colors focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 md:text-sm">
        <option value="info">Information</option>
        <option value="order">Order</option>
        <option value="delivery">Delivery</option>
        <option value="system">System</option>
      </select>}
    </Field>
    <Field id="message" label="Message" error={form.formState.errors.message?.message}>
      {({ id, describedBy, invalid }) => <Textarea {...form.register("message")} id={id} rows={4} aria-describedby={describedBy} aria-invalid={invalid} placeholder="Write the notification message" />}
    </Field>
    <Button type="submit" disabled={isSubmitting || !users.length}>
      {isSubmitting && <Loader2 aria-hidden="true" className="size-4 animate-spin" />}
      {isSubmitting ? "Sending..." : "Send notification"}
    </Button>
  </form>;
}