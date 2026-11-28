import Link from "next/link";
import type { ReactNode } from "react";
import { ArrowRight, Leaf } from "lucide-react";

const nav = [
  ["About", "/about"], ["Services", "/services"], ["Marketplace", "/marketplace"], ["Contact", "/contact"],
] as const;

export function PublicSite({ children }: { children: ReactNode }) {
  return <div className="min-h-screen bg-white text-foreground">
    <a href="#main-content" className="sr-only z-50 rounded bg-white p-3 focus:not-sr-only focus:fixed focus:left-4 focus:top-4">Skip to content</a>
    <header className="sticky top-0 z-40 border-b border-[#e6ece6] bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-[76px] w-full max-w-7xl items-center justify-between px-5 md:px-8">
        <Link href="/" aria-label="AgriLink SL home" className="flex shrink-0 items-center gap-2.5 font-bold tracking-tight text-primary">
          <span className="grid size-10 place-items-center rounded-xl bg-primary text-white"><Leaf size={22} aria-hidden="true" /></span>
          <span className="text-lg">AgriLink <span className="text-accent">SL</span></span>
        </Link>
        <nav aria-label="Main navigation" className="hidden items-center gap-7 md:flex">
          {nav.map(([label, href]) => <Link key={href} href={href} className="text-sm font-medium text-secondary transition hover:text-primary">{label}</Link>)}
        </nav>
        <div className="flex items-center gap-2">
          <Link href="/login" className="hidden rounded-lg px-3 py-2 text-sm font-semibold text-primary hover:bg-[#eff6f0] sm:inline-flex">Sign in</Link>
          <Link href="/register" className="inline-flex shrink-0 items-center gap-2 rounded-lg bg-primary px-3 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-primary-hover sm:px-4">Join <span className="hidden sm:inline">AgriLink</span> <ArrowRight size={16} aria-hidden="true" /></Link>
        </div>
      </div>
      <nav aria-label="Mobile navigation" className="flex gap-5 overflow-x-auto border-t border-[#eef1ed] px-5 py-2.5 md:hidden">
        {nav.map(([label, href]) => <Link key={href} href={href} className="shrink-0 text-sm font-medium text-secondary">{label}</Link>)}
      </nav>
    </header>
    <main id="main-content">{children}</main>
    <footer className="bg-footer text-white">
      <div className="mx-auto grid max-w-7xl gap-10 px-5 py-12 sm:grid-cols-2 md:px-8 lg:grid-cols-4">
        <div className="sm:col-span-2"><Link href="/" className="text-xl font-bold">AgriLink <span className="text-[#e6af4d]">SL</span></Link><p className="mt-3 max-w-sm text-sm leading-6 text-white/70">A digital marketplace bringing Sierra Leone&apos;s agricultural community closer to opportunity.</p></div>
        <div><h2 className="text-sm font-semibold">Explore</h2><ul className="mt-4 space-y-3 text-sm text-white/70">{nav.slice(0, 3).map(([label, href]) => <li key={href}><Link className="hover:text-white" href={href}>{label}</Link></li>)}</ul></div>
        <div><h2 className="text-sm font-semibold">Your account</h2><ul className="mt-4 space-y-3 text-sm text-white/70"><li><Link className="hover:text-white" href="/register">Create an account</Link></li><li><Link className="hover:text-white" href="/login">Sign in</Link></li><li><Link className="hover:text-white" href="/contact">Contact</Link></li></ul></div>
      </div>
      <div className="border-t border-white/10"><p className="mx-auto max-w-7xl px-5 py-5 text-xs text-white/55 md:px-8">© AgriLink SL. Building stronger connections across agriculture.</p></div>
    </footer>
  </div>;
}

export function PageIntro({ eyebrow, title, description }: { eyebrow: string; title: string; description: string }) {
  return <div className="mx-auto max-w-3xl text-center"><p className="text-xs font-bold uppercase tracking-[.18em] text-accent">{eyebrow}</p><h1 className="mt-3 text-4xl font-bold tracking-tight text-foreground sm:text-5xl">{title}</h1><p className="mx-auto mt-5 max-w-2xl text-lg leading-8 text-secondary">{description}</p></div>;
}

export function SectionHeading({ eyebrow, title, body }: { eyebrow: string; title: string; body: string }) {
  return <div className="max-w-2xl"><p className="text-xs font-bold uppercase tracking-[.18em] text-accent">{eyebrow}</p><h2 className="mt-3 text-3xl font-bold tracking-tight text-foreground sm:text-4xl">{title}</h2><p className="mt-4 leading-7 text-secondary">{body}</p></div>;
}
