"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Loader2 } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/shared/field";
import { Input } from "@/components/ui/input";
import { authClient } from "@/lib/auth/client";
import { ApiError } from "@/lib/api/errors";
import { dashboardPath } from "@/lib/auth/routing";
import { loginSchema, type LoginForm } from "@/lib/auth/validation";
import { PasswordInput } from "./password-input";

export function LoginForm({ expired = false, loggedOut = false }: { expired?: boolean; loggedOut?: boolean }) {
  const router = useRouter();
  const [rootError, setRootError] = useState<string | null>(null);
  const form = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
    defaultValues: { username: "", password: "" },
  });
  const isSubmitting = form.formState.isSubmitting;

  async function onSubmit(values: LoginForm) {
    if (isSubmitting) return;
    setRootError(null);
    try {
      const result = await authClient.login(values.username, values.password);
      router.replace(dashboardPath(result.user.role));
      router.refresh();
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        setRootError(error.message || "Invalid credentials or deactivated account.");
      } else if (error instanceof ApiError && error.status === 0) {
        setRootError(error.message);
      } else {
        setRootError(error instanceof ApiError ? error.message : "The request could not be completed.");
      }
    }
  }

  return <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-5" noValidate>
    {(expired || loggedOut) && <Alert>
      <AlertTitle>{expired ? "Session expired" : "Signed out"}</AlertTitle>
      <AlertDescription>{expired ? "Please sign in again to continue. No refresh endpoint is available, so expired sessions must be re-authenticated." : "You have been signed out of this browser session."}</AlertDescription>
    </Alert>}
    {rootError && <Alert variant="destructive"><AlertTitle>Unable to sign in</AlertTitle><AlertDescription>{rootError}</AlertDescription></Alert>}
    <Field id="username" label="Username" description="Use the username you registered with." error={form.formState.errors.username?.message}>
      {({ id, describedBy, invalid }) => <Input {...form.register("username")} id={id} autoComplete="username" aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. amina_kamara" />}
    </Field>
    <PasswordInput {...form.register("password")} id="password" label="Password" error={form.formState.errors.password?.message} description="Passwords are never stored in browser-visible responses." />
    <Button type="submit" size="lg" className="w-full" disabled={isSubmitting}>
      {isSubmitting && <Loader2 aria-hidden="true" className="size-4 animate-spin" />}
      {isSubmitting ? "Signing in..." : "Sign in"}
    </Button>
    <p className="text-center text-sm text-muted-foreground">New to AgriLink? <Link className="font-medium text-primary underline-offset-4 hover:underline" href="/register">Create an account</Link></p>
  </form>;
}