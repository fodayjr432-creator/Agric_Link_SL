import "server-only";
import type { AuthenticatedUser } from "@/types/auth";
import { getAuthContext } from "./profile-server";
export async function getCurrentUser(): Promise<AuthenticatedUser | null> {
  const context = await getAuthContext();
  return context.status === "authenticated" ? context.user : null;
}
