# Gestionnaire de prospection

[![Python](https://img.shields.io/badge/python-3.14+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Description

**Gestionnaire de prospection** is a Python application designed to help manage and track sales prospecting activities. It provides a simple command‑line interface to organize leads, follow‑ups, and notes related to business development.

The project is structured as a [UV](https://github.com/astral-sh/uv)‑based Python package with a console script entry point (`gestionnaire-prospection`).

## Features

- 📝 Manage prospect leads
- 📅 Track follow‑up actions
- 💬 Add notes and comments
- 🔍 Search and filter prospects
- 📊 Basic statistics dashboard

## Installation

### Prerequisites

- Python **>= 3.14**
- [UV](https://github.com/astral-sh/uv) (recommended for fast Python project management)

### Steps

1. **Clone the repository**

   ```bash
   git clone https://github.com/yacouba-kone/gestionnaire-prospection.git
   cd gestionnaire-prospection
   ```

2. **Set up the virtual environment**

   Using UV:

   ```bash
   uv venv
   source .venv/bin/activate   # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   uv sync
   ```

   Or, if you prefer pip:

   ```bash
   pip install -e ".[dev]"
   ```

4. **Verify the installation**

   ```bash
   gestionnaire-prospection --help
   ```

   You should see the CLI help output.

## Usage

Once installed, you can use the `gestionnaire-prospection` command to manage your prospects.

```bash
# List all prospects
gestionnaire-prospection list

# Add a new prospect
gestionnaire-prospection add --name "Acme Corp" --email "contact@acme.com"

# Remove a prospect
gestionnaire-prospection remove --id 42
```

Check `gestionnaire-prospection --help` for all available commands and options.

## Project Structure

```
gestionnaire_prospection/
├── __init__.py
├── __main__.py
├── cli.py           # Command‑line interface implementation
├── models.py        # Data models (Lead, Note, etc.)
├── storage.py       # Local storage (JSON / SQLite)
└── utils.py         # Utility functions
```

The entry point defined in `pyproject.toml` maps to `gestionnaire_prospection:main`.

## License

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/foo`)
3. Commit your changes (`git commit -m 'Add some foo'`)
4. Push to the branch (`git push origin feature/foo`)
5. Open a Pull Request

## Auteur

**Yacouba Kone** – [GitHub](https://github.com/yacouba-kone) – [Email](mailto:40605115+yacouba-kone@users.noreply.github.com)

---

> **Note:** This README is a starting point. Feel free to adapt the sections to better match your project's specific features and workflow.
