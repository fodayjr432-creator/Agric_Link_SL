import { z } from "zod";

export const loginSchema = z.object({
  username: z.string().trim().min(1, "Username is required.").max(150, "Username is too long."),
  password: z.string().min(1, "Password is required."),
});

export const registrationSchema = z.object({
  username: z.string().trim().min(1, "Username is required.").max(150, "Username is too long."),
  email: z.string().trim().min(1, "Email is required.").email("Enter a valid email address.").max(254, "Email is too long."),
  password: z.string().min(6, "Password must be at least 6 characters."),
  confirmPassword: z.string().min(1, "Confirm your password."),
  role: z.enum(["farmer", "buyer", "transporter"]),
  phone: z.string().trim().min(1, "Phone number is required.").max(30, "Phone number is too long."),
  full_name: z.string().trim().min(1, "Full name is required.").max(255, "Full name is too long."),
  district: z.string().trim().min(1, "District is required.").max(100, "District is too long."),
}).refine((values) => values.password === values.confirmPassword, {
  message: "Passwords do not match.",
  path: ["confirmPassword"],
});

export const farmerProfileSchema = z.object({
  farm_location: z.string().trim().min(1, "Farm location is required.").max(255, "Farm location is too long."),
  farm_size_hectares: z.string().trim().refine((value) => !value || Number(value) > 0, {
    message: "Enter a number greater than zero.",
  }),
  community: z.string().trim().max(255, "Community is too long."),
});

export const buyerProfileSchema = z.object({
  buyer_type: z.enum(["individual", "business"]),
  business_name: z.string().trim().max(255, "Business name is too long."),
}).refine((values) => values.buyer_type !== "business" || values.business_name.length > 0, {
  message: "Business name is required for a business buyer.",
  path: ["business_name"],
});

export const businessProfileSchema = z.object({
  business_name: z.string().trim().min(1, "Business name is required.").max(255, "Business name is too long."),
});

export type LoginForm = z.infer<typeof loginSchema>;
export type RegistrationForm = z.infer<typeof registrationSchema>;
export type FarmerProfileForm = z.infer<typeof farmerProfileSchema>;
export type BuyerProfileForm = z.infer<typeof buyerProfileSchema>;
export type BusinessProfileForm = z.infer<typeof businessProfileSchema>;
