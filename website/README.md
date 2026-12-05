# website

The study site: one page, one 13-domain interaction chart, a domain and base-model picker, and an export of the shown values with provenance. Built with Vite and TypeScript.

- `npm ci`, then `npm run build` (projects results/ into the site data, then writes dist/).
- `npm run check` compares every projected field back to results/.
- `npm run preview` serves dist/ on 127.0.0.1.
- `SITE_BASE` sets the base path at build time (default `./`).
- UI-SPEC.md is the design spec; UNSLOP_REVIEW.md is the design review.
