# Workflow: match affiliate products to page recommendations

## Objective
Every page that recommends a product category (compression, supports, pillows, etc.) links to a real, verified product that matches what the page's own cited research says. No product is added without evidence, and none below the site's bar (4.0 stars, meaningful review count).

## Inputs
- Page copy: `site-copy/drafts/*_final.json`
- Existing products: `PRODUCTS` dict in `site-build-tooling/build_multipage.py`
- Rules: `site-build-tooling/build_multipage.py` header comment, `/affiliate-disclosure/` page

## Steps
1. **Audit (tool):** `python3 tools/audit_products.py` writes `.tmp/product_gaps.md`, listing pages that discuss a product category but have no product. This is a keyword first pass; read the flagged page before acting. It can miss pages, so also skim pages that name a treatment.
2. **Pick one gap.** Read that page's section on the category. Note exactly what the cited research says (garment type, strength, material, use).
3. **Shortlist products (manual).** Amazon blocks automated access, so a person opens the product page. For each candidate record: product name, ASIN, star rating, number of ratings, specs that match the research (e.g. mmHg, waist-high).
4. **Apply the bar.** Keep only products at 4.0 stars or higher with a meaningful rating count that match the research. If nothing qualifies, record "no qualifying product" and leave the page without one.
5. **Add the entry** to `PRODUCTS` for that slug: `name`, `why` (one sentence tying it to the page's research), `rating`, `reviews`, `url: amz("ASIN")`. Never invent a rating, count or spec. Use the clean `amz()` URL so the tag is applied.
6. **Spoke pages** reuse the hub page's vetted product only where the spoke's own text names the same intervention.
7. **Rebuild and preview:** `cd site-build-tooling && python3 build_multipage.py`, then view the page on localhost. Check the card, disclosure and link.
8. **Deploy** only on the owner's go-ahead (push to `origin/main`; Netlify builds from `netlify.toml`).
9. **Re-check quarterly:** confirm each product is still sold and the rating is still 4.0 or higher. Remove dead or low-rated entries.

## Outputs
- Updated `PRODUCTS` entries and a rebuilt site
- `.tmp/product_gaps.md` (disposable, regenerate any time)

## Edge cases and lessons
- Amazon shows "Access restricted" to automated agents. Do not work around it. A person verifies each product page.
- Health claims: describe products as things to discuss with a clinician, not treatment. Contraindications (e.g. compression with poor leg circulation) belong in the page text, not only the card.
- Link formats: prefer `amazon.com/dp/ASIN` via `amz()`. Short links (link.amazon, amzn.to) hide the product, so resolve to the ASIN before adding.
- Supplements and diet are higher risk than devices: only add with strong, cited evidence and clear disclosure.
- Update this file whenever the process changes.
