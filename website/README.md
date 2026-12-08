# website

Static Vite site (the photo sheet). `npm ci && npm run build` writes dist/; `npm run check` compares dist/data.json with results/cohort-a1 and checks every chart label against claims.json. `tools/check_export.py <export.json>` checks an exported comparison. `SITE_BASE` sets the base path. Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
