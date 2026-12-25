# Contributing

Thanks for helping. The easiest contributions:

- **Found a mistake** in a scale, a threat, a countermeasure or an OTCC link? Open an issue.
- **Used the kit in a real workshop?** Tell us what was slow or unclear (never share your real results; they are confidential).
- **Better threat scenarios for your sector** (oil and gas, power, water, manufacturing)? Open a pull request on `data/method.yaml`.

Rules:

- Write in your own words. Never paste text from IEC 62443 or other paid standards; identifiers (ZCR, FR, SR, SL) are fine.
- OTCC titles stay short paraphrases; the official NCA Arabic text is binding.
- Keep the wording simple for people new to risk assessment, in English and Arabic.
- Run `python tools/build.py`, `python tools/make_example.py` and `pytest -q` before a pull request (see docs/for-maintainers.md).
