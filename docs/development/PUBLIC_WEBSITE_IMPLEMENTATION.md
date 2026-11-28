# AgriLink SL public website implementation

## Current scope

The public marketing experience uses its own responsive header and footer and does not use the authenticated portal sidebar. Current public routes are:

- `/` - Hero, live marketplace preview, farmer/buyer/business benefits, how it works, platform capabilities, and closing calls to action.
- `/about` — platform overview.
- `/services` — services supported by the current application.
- `/marketplace` — public produce discovery.
- `/marketplace/[listingId]` — public listing details.
- `/contact` — contact information and account/marketplace links.

The hero uses the supplied image at `frontend/public/fresh-harvest-bright-futures.png`. It is rendered with Next.js `Image`, responsive sizing, a descriptive alt text and a landscape aspect ratio to retain the people and produce in the full composition.

## Marketplace data boundary

Marketplace reads use the existing public Django endpoints through the frontend's API architecture:

- `GET /api/marketplace/listings/`
- `GET /api/marketplace/listings/<listingId>/`

The listing serializer includes product name, category, quantity, unit, price, collection location, description and availability fields, but no product image field. Listing cards and detail pages use a labeled placeholder rather than fabricated product photos. Listings are marked available only when active, available and above zero quantity. The detail endpoint exposes only limited farmer fields and no ordering or direct-contact operation; account links are provided without claiming a listing can be ordered.

Search, category and location filters send one supported query parameter at a time to Django. Selecting one filter clears the other controls because Django currently replaces the listing queryset for each query filter rather than combining them. The frontend does not combine filter results locally.

The public contact page contains no form because there is no verified contact information or approved public contact submission endpoint. The backend and database were not changed for this public website work.

## Screenshot

The rendered landing hero was captured from the Next.js development server at desktop and narrow-screen sizes:

![AgriLink SL public landing hero](../screenshots/public-website-hero.png)

![AgriLink SL landing hero at a narrow viewport](../screenshots/public-website-hero-small-screen.png)

Capture date: 2026-11-28. The screenshots verify the rendered public shell, hero copy, calls to action and supplied image. The desktop capture is 1440 × 840 pixels. The narrow-screen capture uses a 512 CSS-pixel viewport and shows the mobile navigation and single-column hero layout. Chromium enforced a 512 CSS-pixel minimum during the attempted 430-pixel capture; narrower phone widths were not verified. The development-mode Next.js indicator is visible at the lower-left corner of the screenshots and is not part of the production site UI.

## Verification and limitations

- The Next.js development server started using the project's installed dependencies and local Node 26 runtime.
- The root page returned HTTP 200 and the hero image rendered in Chrome headless.
- A browser layout probe at 512 CSS pixels reported matching document/body widths, with no horizontal document overflow.
- The screenshot exposed a Next.js prerender warning caused by computing the current year during rendering. The footer was changed to static copyright text; a subsequent dev-server compile and root request completed without that warning.
- `npm run typecheck` passed.
- `npm run lint` passed.
- `npm test` reported 71 passing tests and one failing test in `src/features/admin/components/market-price-form.test.tsx`. That administrator test expects the text `Invalid price` while the component renders a generic backend-error message. Administrator code was outside this task's scope and was left unchanged.
- No production build was run.
- A live Django marketplace request was not available during screenshot capture because no frontend `.env.local` and no local Django server were present. Listing data remains dependent on the configured Django API and its database compatibility.
- No administrator, farmer, buyer or transporter portal work is included here.

## Reproducing the local preview

From `frontend/`, start Next.js on port 3100:

```powershell
node .\node_modules\next\dist\bin\next dev --hostname 127.0.0.1 --port 3100
```

Then capture the desktop screenshot with Chrome installed:

```powershell
New-Item -ItemType Directory -Force ..\docs\screenshots | Out-Null
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --disable-features=Vulkan --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --no-first-run --hide-scrollbars --window-size=1440,840 --virtual-time-budget=8000 "--screenshot=$((Resolve-Path ..\docs\screenshots).Path)\public-website-hero.png" http://127.0.0.1:3100/
```

For the narrow layout, repeat with `--window-size=512,1300` and output to `public-website-hero-small-screen.png`.
