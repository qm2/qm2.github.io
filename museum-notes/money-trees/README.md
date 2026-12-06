# 海外所见汉代摇钱树

Single-page unit at `/museum-notes/money-trees/`. Four collection objects, ten original personal photographs, including four labels. No third-party artwork images.

## Data and build

- `data/works.json`: object identity, collection and viewing museum, city-level map coordinates, dates, material, accession, reviewed prose and photograph associations. Visit dates remain null.
- `data/photos.json`: original archive/upload filename, SHA-256, native dimensions and R2 original/derivative URLs. Photographs are assigned once; labels and alternate views are not separate objects.
- `data/map-land.json` and `map-license.json`: public-domain Natural Earth 1:110m countries subset, drawn in two regional views with different scales. These locate museums, not ancient origins.
- `scripts/build_money_trees.py`: generates the page and inserts its homepage entrance. Called at the end of `scripts/build_museum.py`.
- `money-trees.css` / `money-trees.js`: scoped layout, comparison selector and label deep links. Existing Chinese painting viewer supplies zoom, original-image access and keyboard closing.

Run from the repository root:

```
python3 scripts/build_museum.py
python3 scripts/check_money_trees.py
python3 scripts/check_xiangtangshan.py
python3 scripts/check_money_trees_browser.py http://127.0.0.1:8774
```

The last check requires a running static server and Playwright Chromium. Screenshots go to `/tmp/money-trees-review/`.

## Intake and photography

Source: `/home/qingxi/museum/海外所见汉代摇钱树-照片整理.zip`.
Extracted originals: `/home/qingxi/museum/money-trees-intake/`.
Published originals and derivatives: `https://images.mertonmuseum.com/museum-notes/money-trees/`.
Local upload manifest and checksums: `/home/qingxi/museum/money-trees-assets/`.

The package contains ten original WebP photographs, ten redundant JPEG thumbnails, one CSV and one HTML contact index. The latter twelve files are intake aids, not additional photography. All ten originals are preserved byte-for-byte. The website's 400/800/1280 px previews were made directly from originals, without cropping, retouching or upscaling. No credentials or local upload scripts are in the public repository.

## Research and editorial decisions

Reviewed on 2026-12-05: all four personal labels; SAMA's indexed official object record 2007.12; Portland's full official poster-project article; Princeton's full object record 1999-79; TNM's historical exhibition checklist for TJ-5707. Official links are adjacent to the relevant prose. There are no claims to have read papers listed by these pages.

- SAMA retains the broad Han date supplied by both its label and record, rather than assigning the second-century date of the Portland object to it.
- Portland's label has `2004.114.9a–u`; its teaching page has `2004.114.9A–C`. The stable base identifier is used in the heading, with both suffixes preserved in a note. The museum describes Buddha-like figures and reconstructed components; neither their identities nor repair boundaries are newly diagnosed from photographs.
- Princeton's shared photograph/label includes a distinct horse, `1997-32`; the tree remains `1999-79`. Its full original is shown, with the tree's position explicitly captioned. The collection record says China, not an object-specific excavated Sichuan site.
- TNM's historical display dates are not personal visit dates. Its broad find region and image identifications follow the label/checklist.
- Pictures preserve gallery reflections; small figures remain available for close viewing without speculative facial identifications.

For a future addition, create one work record with its own stable ID, add original/preview metadata to `photos.json`, append the photo IDs to that record, and regenerate. Counts, index, comparison choices and museum list follow these records. The two regional map extents are intentionally limited to this initial four-museum selection; extend the map region configuration when adding a museum outside these views.

## Opening and Portland refinement

The opening now uses Merton's supplied Sichuan background. New supporting sources are in `data/research.json` and appear adjacent to the relevant paragraphs and in the final source panel.

- Xuan Chen, *Eastern Han (AD 25–220) Tombs in Sichuan* (Oxford DPhil, 2014), chapter 3, printed p.169 (PDF p.177), note 449: two rows of two stone coffins at Baozishan, Xinjin, with a money tree between. This passage was read directly; the cited *Chengdu wenwu* 1993.2 report was not separately consulted. No number of deceased or origin for these four museum trees is inferred. Research PDF remains outside the repository.
- He Zhiguo's ECNU page is a 2021 lecture synopsis, not a full research paper. It supports regional distribution and middle/late Eastern Han popularity.
- PSU Chemistry's Bronze Money Tree project describes elemental mapping of one branch, a different-alloy thin tenon and lead/tin solder. No specific point in Merton's photographs is marked as the analyzed repair.
- Portland now opens with profile then oblique original photographs in equal desktop columns / adjacent mobile rows. The crown close-up follows, with the museum's five Buddha-like figures described across the whole trunk rather than counted in that one photo. Photograph identities, original URLs, zoom viewer, comparison and map are preserved.
