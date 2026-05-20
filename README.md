# API Calling with JSON Extra — Complete Lab Solution

This project solves the lab by validating JSON product requests with Pydantic before processing, generating a product listing, validating the output, and returning structured responses.

## Folder structure

```text
api-json-validation-lab/
├── api_json_validation.py          # Main runnable lab file
├── requirements.txt                # Python packages
├── .env.example                    # API key template
├── data/
│   ├── product_valid.json          # Valid request
│   ├── product_invalid.json        # Invalid request
│   ├── product_batch.json          # Mixed valid/invalid batch
│   └── product_malformed.json      # Bad JSON syntax example
├── src/
│   ├── models.py                   # Pydantic input/output models
│   ├── validation.py               # JSON loading and error formatting
│   ├── chatgpt_client.py           # Mock generator and ChatGPT API integration
│   └── handlers.py                 # handle_client_request and batch workflow
├── notebooks/
│   └── api_json_validation_lab.ipynb
├── reports/
│   └── lab_report.md
└── tests/
    └── test_validation.py
```

## Quick start on macOS / VS Code

```bash
cd api-json-validation-lab
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name api-json-validation-lab --display-name "Python (api-json-validation-lab)"
python api_json_validation.py --demo
python api_json_validation.py --file data/product_valid.json
python api_json_validation.py --file data/product_invalid.json
python api_json_validation.py --batch data/product_batch.json
pytest
```

## Using your API key

Copy `.env.example` to `.env` and paste your key:

```bash
cp .env.example .env
```

Edit `.env`:

```text
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

Then run:

```bash
python api_json_validation.py --file data/product_valid.json --use-api
```

Without `--use-api`, the project uses a local mock generator. This is useful for testing and screenshots without spending API credits.

## Submit these files

Submit:
- `api_json_validation.py`
- the `src/` helper files
- `data/product_valid.json`, `data/product_invalid.json`, and `data/product_batch.json`
- screenshots of the three main commands
- `reports/lab_report.md`
- optional: the notebook in `notebooks/`
