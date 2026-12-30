# Dodeka 1.125

All 12 families and 15 styles now support polytonic Greek alongside monotonic Greek and English. Each TTF and full WOFF2 maps 692 Unicode characters. These include all 233 assigned characters in the Greek Extended block, including 218 letter forms. Earlier mapped characters remain available.

## Drawing and building

The [polytonic module](../sources/polytonic.py) uses the existing 1.124 outlines and spacing classes. It builds marks in each family's proportions, including breathing marks, the perispomeni and iota subscript. Its TrueType output enables smart dropout control. Run the [normal build](../README.md#build) to regenerate the UFOs and add the polytonic forms. The same finishing step applies to direct UFO builds. The editable polytonic marks live in the Python module.

## Checks

- Regenerating the 15 base UFOs from the drawing sources matched the checked-in projects. A separate compilation matched the distributed character maps, outlines, metrics, names and layout data.
- OpenType Sanitizer passed all 15 TTFs and 15 WOFF2s. Each corresponding pair had identical character maps, decomposed outline paths and horizontal metrics.
- HarfBuzz shaped all 218 Greek Extended letter forms in each style without a missing glyph. NFC and NFD gave matching glyphs and positioning on the tested letter forms and sample strings, including **φῶς**, **Ἐπιμέλεια καὶ σχεδίασις**, **τῇ**, **Μαΐου** and **ῥυθμός**.
- The offline Fontspector 1.9.3 Google Fonts profile returned 1,692 passes, 1,128 skips, 204 informational results and 30 warnings. There were no failures or errors. The two warnings per style concern the NGCS vendor registry and [automatic web subsetting](web-coverage.md).
- A separate offline FontBakery 1.1.0 Google Fonts run reported 15 failures and 60 warnings. All failures were from `tabular_kerning`. FontBakery infers tabular intent from equal digit advances. These display fonts have optical kerning on numeral pairs and no `tnum` feature. Disable kerning where figures must align in columns. This check also flagged each style in 1.124. Its earlier smart dropout failures are resolved. Warnings cover contour counts, missing article imagery, the vendor registry and automatic subsetting.

The checks cover the full files. Applications may render marks differently. Please report the exact text, font, style and application with any rendering problem.
