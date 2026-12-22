# Testing report

**Date:** 20 December 2026. **Tested on:** Windows 11, against the live website.

- Website: https://zyptol-home.onrender.com
- Source code: https://github.com/triptidvn/zyptol-home

## Summary

| Browser | Live website | Plain files, before release |
|---|---|---|
| Microsoft Edge | 48 of 48 checks passed | 48 of 48 |
| Firefox | 48 of 48 checks passed on the final run | 48 of 48 |
| WebKit (the engine behind Safari) | 48 of 48 checks passed | 48 of 48 |

The same 48 checks also passed in Edge with the Flask app running on this computer.

Two earlier Firefox runs on the live website gave 47 of 48. The failing check collects browser messages. The messages were Firefox remarks about fast page changes and about WhatsApp redirects, not faults on our pages, so the test now leaves out four such remarks by name (see `NOTES` in `tests/test_site.py`).

The tests click through the real pages. They can be repeated at any time (README, "Test it"). Screen sizes: 360, 390, 768, 1024, 1440 and 1920 px wide. These were browser windows of those sizes, not physical phones or tablets.

## What was checked

| Area | Result |
|---|---|
| Every page opens, has one main heading, menu, footer, title, description and picture texts | Passed |
| Internal links, sharing pictures, sitemap, and "not found" page | Passed |
| Shop: five products, three rooms, five needs, sorting | Passed |
| Five product pages: pictures, quantity, related products, WhatsApp message | Passed |
| Cart: add, increase, decrease, remove, totals, still there after reload, empty state, damaged data | Passed |
| Combo builder: minimum two, maximum twelve, ready sets, remove, crate picture, message, add to cart | Passed |
| WhatsApp: official number on every link, full message with products, size, quantities, name, city and note | Passed |
| Forms: business, advertising, contact and refills stop when empty and write every answer into the message | Passed |
| Countdown: equals the real time left, ticks every second, same in India, Los Angeles and Auckland, stops at zero | Passed |
| Phones and tablets: menu, bottom bar, no sideways scroll, buttons at least 44 px high, no cut-off text | Passed |
| JavaScript switched off: products, launch date and WhatsApp links | Passed |

The layouts were also looked at by eye on phone, tablet and desktop screenshots.

## Speed and readability

| Measure | Phone (slow 4G, slowed processor) | Desktop (no limits) |
|---|---|---|
| Main content visible, homepage | 1.4 to 1.9 s (ten visits in a row) | 0.5 to 0.8 s |
| Main content visible, product page and shop | 1.0 to 1.3 s | 0.3 to 0.9 s |
| Downloaded at first load | 104 to 126 KB | 137 to 211 KB |
| Layout movement (CLS) | 0 | 0 to 0.003 |

Measured on the live website in Chromium. In an earlier set of three phone visits to the homepage, two were slow (3.8 and 10.7 s) and one took 1.3 s. This did not happen again in the next ten visits, and the cause was not found.

Text contrast, worked out from the colour values, is at least 5.9:1 for the main text and background pairs. The recommended minimum (WCAG AA) is 4.5:1.

## Problems found and fixed

| Problem | Fix |
|---|---|
| Combo list and crate showed products in alphabetical order | They now follow the shop order |
| On phones, the room title covered the bottles in the picture | The title now sits below the picture |
| On tablets, the first and last bottle in the opening picture were cut off | The picture keeps its shape |
| The first release did not deploy. The Render service is a Static Site that needs `freeze.py`, which had been removed. The old website stayed online. | `freeze.py` is back and exports all pages. Filters, combo links and forms now work without a server. |

**Correction:** earlier versions of this project's documents said the live website ran as a Flask web service. It has always been a Static Site, built from the same Flask code.

## Still to do by hand

- [ ] Send one real WhatsApp message and confirm Zyptol receives it. The tests open the chat but do not send.
- [ ] Open the live site on a real Android phone and an iPhone, also from inside Instagram.
- [ ] Zyptol confirms the details listed in `final_handover.md`.
- [ ] Transfer the repository and hosting to Zyptol's accounts.
