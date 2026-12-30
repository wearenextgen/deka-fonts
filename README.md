# Δώδεκα · Greek and English display fonts

Δώδεκα οικογένειες για ελληνικούς και αγγλικούς τίτλους. Κάθε γραμματοσειρά υποστηρίζει μονοτονικά και πολυτονικά ελληνικά.

Design direction by Georgia Alexia Tsiranidi at Next Gen Creative Systems.

Dodeka brings ten playful display families and two editorial companions together in 15 static styles. Each style supports English, monotonic Greek and polytonic Greek.

![The twelve font families setting Greek and English side by side](documentation/specimen.jpg)

## Choose a family

| Family name | Greek | English |
|---|---|---|
| Neraida Parade | Μια φορά κι έναν καιρό | Once upon a time |
| Tremoula Jelly | Τρέμει το ζελέ | Jelly on a plate |
| Rima Topsy | Ρίμες στο χαρτί | Nursery rhymes |
| Matinee Kefi | Θερινό σινεμά | Open-air cinema |
| Outpost Pindos | Ψηλά στην Πίνδο | High in the mountains |
| Pitsilia Club | Παιχνίδια στη βροχή | Playing in the rain |
| Kerasaki Dot | Γλυκό κεράσι | Sweet cherry |
| Daphne Ribbon | Δάφνη και μέλι | Laurel and honey |
| Lemonaki Soft | Λεμονάδα | Lemonade |
| Tram Glyfada | Τραμ για Γλυφάδα | Tram to Glyfada |
| Stili Press | ΑΘΗΝΑ ΣΗΜΕΡΑ | ATHENS TODAY |
| Plaka Massive | ΝΕΑ ΕΠΟΧΗ | NEW ERA |

[Desktop TTFs](fonts/ttf) and [web WOFF2s](fonts/woff2) are grouped by family. Lemonaki Soft has Light, Regular, Bold and Italic. Each other family has a single Regular style. Use normal kerning and leave vertical space for accented capitals.

## Design and sources

Next Gen Creative Systems developed Dodeka with AI assistance. OpenAI Codex helped design and revise letterforms, write the vector construction and build scripts, and test the results. OpenAI ImageGen produced alphabet studies for Tremoula Jelly, Pitsilia Club, Stili Press and Plaka Massive. A further study provided the basis for lowercase Greek gamma across the collection. Selected shapes from those studies were traced, edited and incorporated into the vector drawings in [generated.py](sources/generated.py).

The [sources](sources) directory contains the Python design masters, OpenType feature generation, editable UFO 3 projects and the Fontmake compiler script.

## Build

Run the following from the project root using Python 3.14 and Bash.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash sources/build.sh
```

The standard build regenerates the UFOs from the Python drawings, replacing existing UFO edits. To compile changes made directly to the UFOs, use `bash sources/build.sh --from-ufo`. The output goes to [fonts](fonts).

The compile step builds additional accented forms from each font’s own drawings and refines the TrueType curves. Keep the Python modules alongside the UFOs. Release 1.123 refines the joins, counter shapes and accent spacing across the collection. See [the review notes](documentation/review-1.123.md). [Web coverage notes](documentation/web-coverage.md) list the differences between the full web fonts and estimated Google Fonts subsets.

## Release 1.125

All 15 styles now include polytonic Greek. Try **φῶς**, **Ἐπιμέλεια καὶ σχεδίασις** and **τῇ** in the [desktop](fonts/ttf) or [web](fonts/woff2) fonts. The new [polytonic source](sources/polytonic.py) runs after the 1.124 finishing and spacing steps. Keep this module when rebuilding from the UFOs. See [the review notes](documentation/review-1.125.md) for the coverage and test results.

## Release 1.124

The 15 styles now use punctuation drawn for their own weight and terminals. The Greek accents and directional quotation marks have been revised. The build applies the editable TrueType finishing steps in [marks124.py](sources/marks124.py) after the base drawings. Each [fit table](sources/fit) contains left classes, right classes and a signed advance adjustment matrix in design units. The generated binaries are the release masters. See the [checks](documentation/review-1.124.md).

## Feedback and licensing

Open an issue with the family, style, text, application and screenshot if you spot a problem. Contributors can use the same format to propose changes. [Next Gen Creative Systems](https://wearenextgen.io/) maintains this project.

All twelve families, including future styles, use the [SIL Open Font License 1.1](OFL.txt). Keep the copyright and license with redistributed font files. See [AUTHORS.txt](AUTHORS.txt) and [CONTRIBUTORS.txt](CONTRIBUTORS.txt).
