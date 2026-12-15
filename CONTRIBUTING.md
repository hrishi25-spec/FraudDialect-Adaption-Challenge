# Contributing

Use Python 3.11 or later and run:

```bash
python scripts/verify_release.py
python -m unittest discover -s tests -v
```

Do not modify the frozen before/after dataset pair, the published hashes or benchmark results to improve reported metrics. Any proposed revision belongs in a new, separately labeled release with documented provenance. Keep benchmark prompts/keys, review logs, API credentials and personal data out of public changes. Report possible safety issues privately as described in [SECURITY.md](SECURITY.md).

Software contributions intended for inclusion must be compatible with the [MIT License](LICENSE) and submitted with the necessary rights. Dataset licensing is separate: see [data/LICENSE.md](data/LICENSE.md) and [NOTICE.md](NOTICE.md). Do not assume that public visibility grants rights over third-party material or Adaption-generated completions.
