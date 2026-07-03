# ableppt

`ableppt` is a Python toolkit for generating editable PowerPoint decks from
structured data. It provides:

- a CLI and Python SDK
- job-based deck rendering
- CSV, Excel, SQL, and Tushare connectors
- dataframe transforms
- composer layouts and themes
- template replacement
- PPT parse/rebuild helpers
- DeckLinter validation

The lower-level editable chart implementation is provided by the sibling
`ablechart` package. This repository contains only the public runtime code and
generic tooling. Private report inputs, templates, generated decks, local data,
and agent skills are intentionally not tracked.

## Install

```bash
pip install -e .
```

## CLI

```bash
ableppt --help
ableppt chart-engine-info
ableppt validate-job /path/to/job.json
ableppt render /path/to/job.json
ableppt validate-ppt /path/to/deck.pptx --json
```

Standalone chart helpers accept explicit input and output paths:

```bash
ableppt render-waterfall /path/to/waterfall.json /path/to/output.pptx
ableppt render-scatter /path/to/scatter.json /path/to/output.pptx
ableppt render-bubble /path/to/bubble.json /path/to/output.pptx
ableppt render-range-snapshot /path/to/range_snapshot.json /path/to/output.pptx
```

## SDK

```python
from ableppt import render_job, validate_job, validate_ppt

validate_job("/path/to/job.json", dry_run=True)
result = render_job("/path/to/job.json")
validate_ppt(result["output"])
```

## Repository Boundary

This public repository should contain source code, tests, packaging metadata,
and generic documentation only.

Do not commit:

- customer or personal report inputs
- local market data extracts
- generated `.pptx`, `.pdf`, `.xlsx`, `.xlsm`, or `.sqlite` files
- private PowerPoint templates
- agent-local skills or workspace instructions

Use a local workspace outside the repository for private jobs and generated
artifacts, for example:

```text
../.local/ableppt/<task-slug>/
  job.json
  data/
  output/
```

When creating real reports, prefer absolute paths in job files so outputs do not
land inside the repository by accident.

## Development

```bash
pytest tests/test_system_contract.py
```
