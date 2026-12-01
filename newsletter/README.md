# Plu Ultra monthly member newsletter (HQ-free)

One template for every studio. Each studio/month is a JSON data file in `studios/`.

## Build
1. `python3 build_masthead.py "<Studio>" "<Month>" "<Year>" "<pill teaser>" out.png`
   (needs the `heathbowen-blip/partners` repo cloned at /home/claude/heathbowen-blip/partners for Gotham Narrow fonts + logo; Playwright + Chrome)
2. Crop photos from the ORIGINAL member upload (never from a slide), push to `email/<YYYY-MM>/` in this repo,
   and reference them by commit-pinned raw URLs.
3. `python3 newsletter_gen.py studios/<slug>_<YYYY-MM>.json out/`
4. Publish the finished HTML to `email/<YYYY-MM>/<slug>_newsletter.html` so HighLevel can load it.

## Load into HighLevel (pilot studios)
Marketing > Emails > Templates > New > Blank template > Code editor. Click into the code pane, Ctrl+A,
then run in the page: `document.execCommand('insertText', false, await fetch(RAW_URL).then(r=>r.text()))`. Rename, save.

## Rules
- Lead with one CTA (first section). Sections drop automatically when empty (e.g. no events).
- MOTM: use most of the submission; newest submission within 60 days, never repeat; crop to the member only
  (ask Heath if a photo has more than one person); full head in frame.
- Brand: navy #211551, red #d6001c, white/open masthead (no ghost text), light footer.
