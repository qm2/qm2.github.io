# Ancient Egyptian Art / Houses of Eternity

First edition: 2026-12-08. Routes remain under `ancient-egypt/`; the first essay is `coffins/`.

## Editing and rebuilding

- `coffins/data/works.json`: 31 **records** including the Sidon comparison (E02) and a sacred ibis coffin (E30). E21 is an ensemble; E23 and E27 include multiple components. Owner, viewing museum, ancient location and visit date are separate fields.
- `photos.json`: 89 selected source photographs plus seven derived details. Each detail points back to its source photograph. Public URLs use the existing R2 custom domain; source files are not in Git.
- `editorial.json`: the ordered selection, group membership, cover and short-title overrides, seven chapters, seven long readings and source links; `knowledge.json` supplies the shared historical, type, icon, text and site entries. Update this file instead of generated HTML.
- `museums.json`: 12 confirmed viewing institutions. E11 is a Met loan photographed at Carlos. Houston E12–14 are at HMNS and E29–34 at MFAH.
- `egypt.css` and `egypt.js`: topic-scoped layouts, native disclosures, URL filters, map selection, incremental timeline controls and shared photograph viewer integration.
- `scripts/build_egypt.py`: generates 15 pages and the museum homepage entrance. Also called by the normal `scripts/build_museum.py` build.

Run from the website root:

```sh
python3 scripts/build_egypt.py
python3 scripts/check_egypt.py
python3 scripts/build_museum.py
```

Browser test (Python Playwright, Chromium, automatic loopback HTTP server):

```sh
python3 scripts/check_egypt_browser.py
```

Screenshots and browser results default to `/tmp/egypt-browser-qa`, outside the repository. Tests cover 1440/820/390/320px layouts, the museum map links, filters/history/reset, chronological short steps, deep links, fullscreen photos/labels, and opt-in human-remains photography.

## Selection and Houston additions

The gallery in editorial.json defines ordered picks and four non-overlapping groups. Work IDs and photographs are shared with the atlas. Home group fragments, legacy chapters and atlas object links remain addressable. Visitors without scripting can read the complete list with native disclosures.

MFAH photographs 4664–4686 include two illustrated keys to Pedi-Osiris and a shared label (4686) for E32–34. The Wilson exhibition illustration identifies the purple-clad girl (4683). Follow the photographed label for her date. For E29–31 the museum dates are used for sorting, with the differing field labels retained in notes. Viewers use metadata-free public display copies in ancient-egypt/images/mfah. For four views the larger WebP also serves as the zoom image.

## Sources and boundaries

The supplied v2 research package was the intake authority, cross-checked with the photographed labels and accessible museum records. Selected photographs 3837–3912 retain original package IDs. Raw package and all 76 originals remain in the local museum archive; no raw PDF, ZIP, EXIF, uncertain extra photograph or credentials are published. The media staging folder retains original SHA-256 intake audit, upload manifest and public SHA-256 verification report.

Excluded from this edition: E04 (conditional Vatican identification), E08 (unidentified cabinet), E20 (additional unwrapped mummy); photos 3884/3885 (shabtis) and duplicate 3898. E07 was added at the user's express request after reading its technical study. E23 remains a single cabinet view with two catalogue references: do not assign each visible component to a person without new evidence. E12 and E27 must not be represented as original complete sets.

Main additional readings checked: museum entries for Meret-it-es, Tabakenkhonsu, Harkhebit, Wah, Senbi, the Vatican shroud and Walters cartonnage; the Met educational resource's relevant religion/art sections; Met Middle Kingdom/Wah essays; UCL chronology. For E07, the complete Lacovara et al. JARCE 51 (2015), 65–74 was read alongside the 2011 Emory conservation report, the 2023 Carlos provenance article and the photographed label. Its headrest and some reconstructed body parts are modern; no scientific images are copied into the site. The separate 2015 Meret-it-es conservation reference is listed as further reading only.

Names without an established Chinese equivalent remain in English. Differing older labels/current catalogue dates are retained in notes. Where catalogue access was blocked, supplied research and the photographed label are identified as the basis. No visit dates are inferred from filenames; no hieroglyphic inscriptions are newly deciphered from photographs.

All human-remains object photos (E07/E10/E12/E13) are behind an explicit native disclosure. Photo 3894 includes a different mummy in the distant background and is separately gated; it is not a cover. Closed decorated cartonnage is presented as funerary artwork. Share previews use Meret-it-es rather than human remains.

## Adding future visits

Reuse existing object IDs for repeat visits; append photo IDs and verified observations. Add a new museum only to `museums.json`; maps and counts derive from records. Never infer ownership from viewing venue. Add a new record to `works.json` with its evidence status before considering a long reading. Keep complete original photos privately; generate EXIF-free JPEG viewing copies and proportional, non-upscaled WebP variants from originals, register actual pixel widths in `photos.json`, upload and verify public image URLs before building. Preserve stable old URLs when changing an image; use a new derivative key rather than silently overwriting another composition.

Natural Earth 1:110m land geometry is reused from the existing Homer dataset (public domain); map circles locate modern viewing museums, not archaeological sites. Timeline cards are chronological but explicitly not a proportional year scale; period ranges remain visible.

## V2 learning framework (2026-12-08)

`coffins/data/knowledge.json` is the reusable reference source: 11 historical periods, 12 object types, 17 icon entries, five textual traditions, 15 regional sites and six discoveries. The independent routes are `guide/`, `types/`, `beliefs/`, `sites/`, and `research/`; `yellow-coffins/` is the seventh close reading. The site now builds 15 pages. Legacy `guide/#nut`, `#ba`, `#isis`, `#horus`, `#wedjat`, `#texts`, etc. retain link entrances to the expanded entries.

Object relations live on **works**, not repeated membership lists: `period_ids`, `type_ids`, `site_links` (with basis), `icon_ids`, `discovery_ids`, `person`, and `tomb`. Dates keep their existing start/end and human-readable uncertainty. Add a work and its relation IDs; maps, counts, period/type/site lists and the people index are derived at build time. Add an editorial reading only after researching it; its object links create reciprocal catalogue links. IDs and prior photograph URLs must remain stable. Unknown fields stay null.

For a new visit: (1) match the accession and owner, (2) retain the real viewing venue separately, (3) append photographs to the existing work or create one new ID, (4) select verified relation IDs, (5) register sources and build. Do not place an object's point at a named archaeological site merely because it belongs to that region. Future travel/exhibition references in `research/` are not visited records.

Five new genuine crops (seven in total) link back to original photographs. The smallest, the Thoth vignette, is only 211 × 121 pixels and remains small: no upscaling, sharpening reconstruction or invented inscription. All 76 package files were visually reviewed and their intake hashes retained. The v2 scope was 25 records / 66 source photographs / 11 museums. No third-party artwork photographs were added.

New research read: UCL historical/mummification pages; Met Rishi coffin and Tabakenkhonsu/Harkhebit/Wah records; the Fitzwilliam funerary-text overview; Australian Museum afterlife/text explanations; Faces Revealed yellow-coffin project; IFAO Tanis mission; MFA Tomb 10A overview; Egyptian Ministry accounts of DB320/Bab el-Gasus and KV46; current Cleveland and photographed Walters labels. The Vatican project is a further research entrance, not a claim to have read its entire bibliography. Meret-it-es 2015 technical paper remains bibliographic only; Taymen and the specific Amasis-dated Leiden comparison remain unresolved.

Natural Earth `nile.geojson` is public-domain generalized river geometry. Site markers are approximate regional locators checked against the UCL map index, not surveyed tomb coordinates; nearby nodes share a main-map label and remain separate in the index. No ancient travel routes are drawn.

Interaction rule: **never apply transforms to generic `summary span` selectors**. The inherited global 45-degree rule was removed after the user's report. Egyptian disclosures use plus/minus text with no rotation. Browser checks inspect every summary's computed transform in both states, in addition to images, zoom, navigation, maps and responsive layout.
