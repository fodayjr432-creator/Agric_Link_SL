import type { AdminUser } from "./types";

export function canDeactivateUser(user: AdminUser, currentUserId: string, activeAdminCount: number): boolean {
  if (!user.is_active) return false;
  if (user.id === currentUserId) return false;
  if (user.role === "administrator" && activeAdminCount <= 1) return false;
  return true;
}