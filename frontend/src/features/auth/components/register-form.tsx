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
import { ApiError, fieldErrorsFromPayload } from "@/lib/api/errors";
import { dashboardPath, onboardingPath } from "@/lib/auth/routing";
import { registrationSchema, type RegistrationForm } from "@/lib/auth/validation";
import { PasswordInput } from "./password-input";

const districts = [
  "Western Area Urban",
  "Western Area Rural",
  "Eastern",
  "Northern",
  "North Western",
  "Southern",
];

export function RegisterForm() {
  const router = useRouter();
  const [rootError, setRootError] = useState<string | null>(null);
  const form = useForm<RegistrationForm>({
    resolver: zodResolver(registrationSchema),
    defaultValues: {
      username: "", email: "", password: "", confirmPassword: "", role: "farmer",
      phone: "", full_name: "", district: "",
    },
  });
  const isSubmitting = form.formState.isSubmitting;

  async function onSubmit(values: RegistrationForm) {
    if (isSubmitting) return;
    setRootError(null);
    try {
      const result = await authClient.register({
        username: values.username,
        email: values.email,
        password: values.password,
        role: values.role,
        phone: values.phone,
        full_name: values.full_name,
        district: values.district,
      });
      const destination = result.user.role === "buyer"
        ? `${onboardingPath("buyer")}?welcome=1`
        : result.user.role === "farmer"
          ? onboardingPath("farmer")
          : result.user.role === "transporter"
            ? onboardingPath("transporter")
          : dashboardPath(result.user.role);
      router.replace(destination);
      router.refresh();
    } catch (error) {
      if (error instanceof ApiError) {
        const fields = fieldErrorsFromPayload(error.payload);
        for (const [name, message] of Object.entries(fields)) {
          form.setError(name as keyof RegistrationForm, { message });
        }
        setRootError(Object.keys(fields).length ? "Please correct the highlighted fields." : error.message);
      } else {
        setRootError("The request could not be completed.");
      }
    }
  }

  return <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-5" noValidate>
    {rootError && <Alert variant="destructive"><AlertTitle>Unable to create account</AlertTitle><AlertDescription>{rootError}</AlertDescription></Alert>}
    <div className="grid gap-5 sm:grid-cols-2">
      <Field id="username" label="Username" error={form.formState.errors.username?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("username")} id={id} autoComplete="username" aria-describedby={describedBy} aria-invalid={invalid} placeholder="e.g. amina_kamara" />}
      </Field>
      <Field id="email" label="Email address" error={form.formState.errors.email?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("email")} id={id} type="email" autoComplete="email" aria-describedby={describedBy} aria-invalid={invalid} placeholder="name@example.com" />}
      </Field>
      <Field id="full_name" label="Full name" error={form.formState.errors.full_name?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("full_name")} id={id} autoComplete="name" aria-describedby={describedBy} aria-invalid={invalid} placeholder="Amina Kamara" />}
      </Field>
      <Field id="phone" label="Phone number" error={form.formState.errors.phone?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("phone")} id={id} type="tel" autoComplete="tel" aria-describedby={describedBy} aria-invalid={invalid} placeholder="+232 77 000 000" />}
      </Field>
      <Field id="district" label="District" error={form.formState.errors.district?.message}>
        {({ id, describedBy, invalid }) => <Input {...form.register("district")} id={id} list="district-options" autoComplete="address-level1" aria-describedby={describedBy} aria-invalid={invalid} placeholder="Select or enter district" />}
      </Field>
      <Field id="role" label="Account type" error={form.formState.errors.role?.message}>
        {({ id, describedBy, invalid }) => <select {...form.register("role")} id={id} aria-describedby={describedBy} aria-invalid={invalid} className="h-8 w-full rounded-lg border border-input bg-transparent px-2.5 py-1 text-base outline-none transition-colors focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 md:text-sm">
          <option value="farmer">Farmer</option>
          <option value="buyer">Buyer</option>
          <option value="transporter">Transporter</option>
        </select>}
      </Field>
    </div>
    <datalist id="district-options">{districts.map((district) => <option key={district} value={district} />)}</datalist>
    <PasswordInput {...form.register("password")} id="password" label="Password" error={form.formState.errors.password?.message} description="At least 6 characters, as required by the backend." />
    <PasswordInput {...form.register("confirmPassword")} id="confirmPassword" label="Confirm password" error={form.formState.errors.confirmPassword?.message} />
    <Button type="submit" size="lg" className="w-full" disabled={isSubmitting}>
      {isSubmitting && <Loader2 aria-hidden="true" className="size-4 animate-spin" />}
      {isSubmitting ? "Creating account..." : "Create account"}
    </Button>
    <p className="text-center text-sm text-muted-foreground">Already have an account? <Link className="font-medium text-primary underline-offset-4 hover:underline" href="/login">Sign in</Link></p>
  </form>;
}
