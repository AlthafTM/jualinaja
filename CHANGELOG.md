# Changelog

Each published `main` update gets a new version and matching release notes. Local experiments and uncommitted work do not create releases.

## [0.11.1] - 2026-11-29

- Secure cloud demo seeding, reuse the existing managed-host configuration, and document collaborator publishing access.
- See [release notes](releases/0.11.1.md).

## [0.11.0] - 2026-11-29

- See [release notes](releases/0.11.0.md).

## [0.10.7] - 2026-11-29

- Keep session tokens out of login and signup response bodies and restrict cloud static serving to public files.
- See [release notes](releases/0.10.7.md).

## [0.10.6] - 2026-11-29

- See [release notes](releases/0.10.6.md).

## [0.10.5] - 2026-11-29

- See [release notes](releases/0.10.5.md).

## [0.10.4] - 2026-11-10

- See [release notes](releases/0.10.4.md).

## [0.10.3] - 2026-11-10

- See [release notes](releases/0.10.3.md).

## [0.10.2] - 2026-11-10

- See [release notes](releases/0.10.2.md).

## [0.10.1] - 2026-11-10

- See [release notes](releases/0.10.1.md).

## [0.10.0] - 2026-11-10

- See [release notes](releases/0.10.0.md).

## [0.9.1] - 2026-11-10

- Move post authors above card content and include PythonAnywhere deployment support. See [release notes](releases/0.9.1.md).

## [0.9.0] - 2026-11-10

- Prepare persistent cloud hosting, add profile photos, and select language from browser preferences. See [release notes](releases/0.9.0.md).

## [0.8.3] - 2026-11-10

- Enable direct wanted reactions and make the entire item card open its detail. See [release notes](releases/0.8.3.md).

## [0.8.2] - 2026-11-10

- Remove internal card dividers from items and wanted posts. See [release notes](releases/0.8.2.md).

## [0.8.1] - 2026-11-09

- Unify item and wanted reactions, group passive card counts, and move share/report into the detail toolbar. See [release notes](releases/0.8.1.md).

## [0.8.0] - 2026-11-09

- Add card save/comment actions, refine home/detail controls, and publish bilingual policy pages plus a bug-report portal. See [release notes](releases/0.8.0.md).

## [0.7.1] - 2026-11-09

- Float mobile navigation above the bottom safe area and keep selected labels at normal weight. See [release notes](releases/0.7.1.md).

## [0.7.0] - 2026-11-08

- Share one HTML shell across the five main screens, add internal navigation/lifecycle guards and refine mobile category text, spacing and bottom-navigation shape. See [release notes](releases/0.7.0.md).

## [0.6.5] - 2026-11-08

- Guard task screens against inserted catalog bars, centre guest account content, unify form-footer spacing and remove Pages preview banners/copy. See [release notes](releases/0.6.5.md).

## [0.6.4] - 2026-11-08

- Remove search from wanted/sell/account screens, simplify the account entry view and normalize location-control spacing in the catalog. See [release notes](releases/0.6.4.md).

## [0.6.3] - 2026-11-08

- Simplify wanted/sell/account navigation, centre and round account panels, widen the fashion icon, hide the visual catalog count and turn the home introduction into a solid card. See [release notes](releases/0.6.3.md).

## [0.6.2] - 2026-11-08

- Isolate the circular theme reveal from page animations, thin hover outlines, align dropdown arrows, and move wanted reactions to accessible footer icons. See [release notes](releases/0.6.2.md).

## [0.6.1] - 2026-11-08

- Fix theme reveal flashes, tighten violet/lime hover outlines, refine input/action spacing and category icons, add permission-based city filtering and publish the branded 404 page. See [release notes](releases/0.6.1.md).

## [0.6.0] - 2026-11-08

- Integrate the moderator-capable backend/features and add React/Tailwind catalog components, 4:3 photos, responsive layouts, rounded icons, lime accents and revised transitions.
- Preserve the working Pages preview and attach a frontend-only deployment package for the Instabox collaborator. See [validation and limits](releases/0.6.0.md).

## [0.5.2] - 2026-11-08

- Restore Pages preview fetches from bundled sample data, retain a separate live-app link, and correct the existing backend connection guidance. See [release notes](releases/0.5.2.md).

## [0.5.1] - 2026-11-07

- Correct translation scanning of inline theme code and add the missing CORS preflight error translation to unblock Pages deployment. See [release notes](releases/0.5.1.md).

## [0.5.0] - 2026-11-07

- Refresh search/navigation, responsive panel widths, charcoal/violet/lime colors, real reference photography and theme/scroll motion.
- Prepare the supplied Instabox backend connection with opt-in CORS/cookie configuration and connected Pages export. See [validation and limits](releases/0.5.0.md).

## [0.4.0] - 2026-11-07

- Polish rounded typography, search alignment, controls, contextual sample illustrations and required-field labels.
- Add complete UI translation coverage and the requested JualinAja browser title/favicon; preserve product link metadata. See [validation and limits](releases/0.4.0.md).

## [0.3.0] - 2026-11-07

- Rebuild the marketplace layout, filters, cards, account panels and shared spacing system.
- Use square catalog images, a 4:3 detail gallery, light mode by default and reduced-motion-aware transitions. See [validation and limits](releases/0.3.0.md).

## [0.2.0] - 2026-11-07

- Refresh the UI with the supplied logo, local Exo 2 font, consistent three-color theme, labeled icons and mobile navigation.
- Restore category links and fix backend condition filtering. See [validation and known limits](releases/0.2.0.md).

## [0.1.1] - 2026-11-07

- See [release notes](releases/0.1.1.md).

## [0.1.0] - 2026-11-07

- Apply the purple/lavender/green palette across all seven pages, shared controls, light/dark themes, favicon and demo illustrations; initialize the system theme correctly while preserving manual selection.
- Add `app/`: JualinAja marketplace running on a dependency-free Python server with SQLite storage and photo upload.
- Accounts: email and password (PBKDF2-HMAC-SHA256, 200k rounds) with HttpOnly cookie sessions; ownership checked server-side on every write.
- Marketplace flows: listings (create, mark sold, delete), wanted board with price range, offers with proposed/accepted/declined/withdrawn states, per-listing chat, reviews limited to accepted offers, reports, blocks, saved items, saved searches with new-match counts.
- Discovery: server-side filters (keyword, category, city, condition, price range, status, sort), pagination with "load more", URL-backed state.
- `/p/<id>` serves the listing page with Open Graph tags so link previews are correct.
- Add `app/tests/api_smoke.py` covering 38 API checks, including negative cases. See [release notes](releases/0.1.0.md).

## [0.0.2] - 2026-11-07

- Recommend Cloudflare's official `security-audit` skill in repository rules, contributor instructions and the README, with optional installation and explicit audit scope.
- Document the verified upstream revision and portable setup choices in [skill setup](docs/SKILLS.md). See [release notes](releases/0.0.2.md).

## [0.0.1] - 2026-11-07

- Establish the shared GDGoC ITB Stack Hackathon workspace and JualinAja product context.
- Include the Carousell REA PDF, full text, screenshots and source evidence.
- Add AI collaboration rules, explicit publish authorization, remote-overlap checks and versioned GitHub Releases.
- Add reproducible workflow tests and release validation. See [release notes](releases/0.0.1.md).
