import "server-only";
import { cache } from "react";
import { cookies } from "next/headers";
import type { AuthenticatedUser, RoleProfile } from "@/types/auth";
import { ACCESS_COOKIE } from "./cookies";
import { ApiError } from "@/lib/api/errors";
import { requestDjango } from "@/lib/api/django";
import { isBackendRole, roleProfilePath } from "./routing";

export type AuthContext =
  | { status: "authenticated"; user: AuthenticatedUser; profile: RoleProfile | null }
  | { status: "anonymous" }
  | { status: "expired" }
  | { status: "unavailable" };

export const getAuthContext = cache(async (): Promise<AuthContext> => {
  const token = (await cookies()).get(ACCESS_COOKIE)?.value;
  if (!token) return { status: "anonymous" };

  let user: AuthenticatedUser;
  try {
    user = await requestDjango<AuthenticatedUser>("/auth/profile/", {}, token);
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) return { status: "expired" };
    return { status: "unavailable" };
  }

  if (!isBackendRole(user.role)) return { status: "unavailable" };

  const path = roleProfilePath(user.role);
  if (!path) return { status: "authenticated", user, profile: null };

  try {
    const profile = await requestDjango<RoleProfile>(path, {}, token);
    return { status: "authenticated", user, profile };
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) return { status: "expired" };
    if (error instanceof ApiError && error.status === 404) return { status: "authenticated", user, profile: null };
    return { status: "unavailable" };
  }
});