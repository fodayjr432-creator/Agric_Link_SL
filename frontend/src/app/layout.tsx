import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";
import { AppProviders } from "./providers";

export const metadata: Metadata = {
  title: { default: "AgriLink SL", template: "%s | AgriLink SL" },
  description: "Explore agricultural produce listings and connect with Sierra Leone's farming community through AgriLink SL.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return <html lang="en"><body className="min-h-screen antialiased"><AppProviders>{children}</AppProviders></body></html>;
}
