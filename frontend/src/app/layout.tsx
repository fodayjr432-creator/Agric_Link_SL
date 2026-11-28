import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";
import { AppProviders } from "./providers";

export const metadata: Metadata = {
  title: { default: "AgriLink SL", template: "%s | AgriLink SL" },
  description: "A marketplace connecting Sierra Leone's farmers, buyers and transporters.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return <html lang="en"><body className="min-h-screen antialiased"><AppProviders>{children}</AppProviders></body></html>;
}
