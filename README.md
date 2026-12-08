# Quiet Falls — Hidden Waterfalls Site

A static site (plain HTML/CSS, no build step) for selling limited-copy guides to hidden
waterfalls and swimming holes. Each guide is capped at a small number of copies and then
retired forever, so the places never get over-popularized.

## Files

- `index.html` — home page: hero, how it works, guide listings with copies-left counters,
  the Quiet Promise, journal teasers, email signup placeholder
- `guide.html` — template for a single guide's sales page (copy it per waterfall)
- `assets/` — images (`hero.webp`, `falls-01.webp`, `falls-02.webp` are AI-generated
  placeholders — swap in real photos of each spot, taken without location metadata)

## Put it on GitHub Pages

1. Create a GitHub account if you don't have one (github.com/signup).
2. Create a new **public** repository, e.g. `quiet-falls`.
3. Upload all files in this folder (keep the folder structure: `index.html` at the top
   level, images inside `assets/`).
4. In the repo: **Settings → Pages → Build and deployment → Source: Deploy from a branch**,
   branch `main`, folder `/ (root)`. Save.
5. After a minute or two the site is live at `https://<your-username>.github.io/quiet-falls/`.

## Later steps (when ready)

- **Custom domain:** buy the domain, add it under Settings → Pages → Custom domain, and
  add the DNS records GitHub shows you. A `CNAME` file in the repo root holds the domain.
- **Payments:** create a product per guide on Gumroad (easiest copy-limit support:
  set the max purchase quantity to the cap) or Stripe Payment Links, then replace the
  placeholder Buy buttons' links in `guide.html` and `index.html`.
- **Enforcing the cap:** set the inventory limit in Gumroad/Stripe to the guide's cap.
  When it sells out, mark the card "RETIRED" on the home page and delete the product.
- **Email list:** connect the signup form to Buttondown or Mailchimp (free tiers) by
  replacing the form's `onsubmit` placeholder with the provider's form action URL.
- **Real listings:** replace the placeholder falls (Fern Grotto, Deep Pool) with real
  spots. Keep exact locations out of the public pages — region + hike stats only.
  Strip EXIF/GPS data from photos before uploading them.

## Tags — how to set them

Every listing has a row of tag chips. To change them, open the page's HTML file, find the
`<!-- TAGS ... -->` comment above the card, and edit the words inside the `<span class="tag">`
chips. Add or remove whole chip lines to add or remove tags. Keep to these standard values
so listings stay consistent (and can become filters/search later):

- **Type** (one or more): `💧 Waterfall` · `🏊 Swim hole` · `🌊 Creek / river spot` · `🏞 Lake` · `✨ Something else`
- **Difficulty** (exactly one): `⛰ Difficulty: Easy` · `⛰ Difficulty: Moderate` · `⛰ Difficulty: Hard`
- **Distance**: `🥾 X.X mi round trip`
- **Swimming**: covered by the `🏊 Swim hole` type chip, or `🚫 No swimming` when there is none
- **Hammock** (exactly one): `🌲 Hammock: Yes` · `🌲 Hammock: No` — whether the spot has good trees for hanging a hammock
- **Crowd level** (exactly one): `👥 Weekend crowds` (people will be there on weekends) · `🌿 Quiet weekends` (empty even on weekends) · `🦉 Almost always empty` · `👻 Extremely empty`
- **Cliff jumping** (only when the spot has it): `🤸 Cliff jumping: Yes` — omit the chip entirely when there is none
- **Best season**: `☀ Best: Jun–Sep` (use month abbreviations)
- **Status** (exactly one): `● Open` (class `tag status-open`) · `● Retired` (class `tag status-retired`) · `● Coming soon` (class `tag`)
- **Area** is set by which area page the card lives on (Olympics / North Cascades /
  Central Cascades / South Cascades) and by the region line under the title.

The same tags appear in each guide PDF's "trip at a glance" section — keep the two in sync.

## Placeholders to replace

- Site name "Quiet Falls" (working title — appears in `index.html` and `guide.html`)
- Prices, copy caps, regions, distances on each card
- The three journal posts (currently "Coming soon" teasers)
- Hero and card photos (AI placeholders for now)
