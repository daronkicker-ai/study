import csv
import contextlib
import io
import json
import os
import re
import sys
import warnings
from pathlib import Path

try:
    import pandas as pd
except Exception:
    pd = None

# Suppress noisy GIO warnings from GTK on Windows.
os.environ.setdefault("GIO_USE_VFS", "local")

# Suppress Python warnings to keep console clean.
warnings.filterwarnings("ignore")


DATA_DIR = Path(__file__).resolve().parent / "data"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
FONTS_DIR = Path(__file__).resolve().parent / "fonts"


def ensure_directories():
    for directory in (DATA_DIR, TEMPLATES_DIR, OUTPUT_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def list_files(directory: Path, extensions: tuple[str, ...]) -> list[Path]:
    return sorted(
        [p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in extensions]
    )


def print_menu(title: str, options: list[str]) -> None:
    print(f"\n{title}")
    for idx, item in enumerate(options, start=1):
        print(f"{idx}) {item}")


def auto_select(options: list[str], label: str) -> str:
    if not options:
        raise ValueError(f"Нет вариантов для {label}.")
    selected = options[0]
    print(f"Автовыбор: {label}: {selected}")
    return selected


def read_csv_file(path: Path) -> list[dict]:
    if pd is not None:
        df = pd.read_csv(path)
        return df.to_dict(orient="records")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def read_json_file(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("invoices", "items", "data"):
            value = data.get(key)
            if isinstance(value, list):
                return value
        return [data]
    return []


def normalize_key(key: str) -> str:
    return re.sub(r"[^a-z0-9]", "", key.lower())


def detect_invoice_key(records: list[dict]) -> str | None:
    if not records:
        return None
    sample = records[0].keys()
    normalized = {normalize_key(k): k for k in sample}
    for candidate in ("invoiceid", "invoice_id", "invoice", "id"):
        normalized_candidate = normalize_key(candidate)
        if normalized_candidate in normalized:
            return normalized[normalized_candidate]
    return None


def list_invoice_ids(records: list[dict], key: str) -> list[str]:
    values = []
    for record in records:
        value = record.get(key)
        if value is None or str(value).strip() == "":
            continue
        values.append(str(value))
    return sorted(set(values))


def find_record_by_invoice(records: list[dict], key: str, invoice_id: str) -> dict | None:
    for record in records:
        if str(record.get(key)) == invoice_id:
            return record
    return None


def render_template(template_text: str, context: dict) -> str:
    def replace_match(match: re.Match) -> str:
        key = match.group(1).strip()
        return str(context.get(key, ""))

    rendered = re.sub(r"\{\{\s*([^}]+)\s*\}\}", replace_match, template_text)
    return rendered


def find_font_path() -> Path | None:
    candidates = [
        FONTS_DIR / "DejaVuSans.ttf",
        FONTS_DIR / "Roboto-Regular.ttf",
        Path("C:/Windows/Fonts/DejaVuSans.ttf"),
        Path("C:/Windows/Fonts/Roboto-Regular.ttf"),
        Path("/Library/Fonts/DejaVuSans.ttf"),
        Path("/Library/Fonts/Roboto-Regular.ttf"),
        Path("/System/Library/Fonts/Roboto-Regular.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def build_font_rule() -> str:
    font_path = find_font_path()
    if font_path:
        return f"""
        @font-face {{
            font-family: 'InvoiceFont';
            src: url('file:///{font_path.as_posix()}');
        }}
        body {{
            font-family: 'InvoiceFont', 'DejaVu Sans', 'Roboto', sans-serif;
            -webkit-font-smoothing: antialiased;
            text-rendering: optimizeLegibility;
        }}
        """

    if sys.platform.startswith("win"):
        fallback = "'Segoe UI', 'Arial', sans-serif"
    elif sys.platform == "darwin":
        fallback = "'Helvetica Neue', 'Arial', sans-serif"
    else:
        fallback = "sans-serif"

    return (
        "body { "
        f"font-family: {fallback}; "
        "-webkit-font-smoothing: antialiased; "
        "text-rendering: optimizeLegibility; "
        "}"
    )


def build_html(template_text: str, record: dict) -> str:
    rendered = render_template(template_text, record)
    font_rule = build_font_rule()

    return f"""
    <html>
      <head>
        <meta charset="utf-8" />
        <style>
          {font_rule}
        </style>
      </head>
      <body>
        {rendered}
      </body>
    </html>
    """


def open_pdf(path: Path) -> None:
    if sys.platform.startswith("win"):
        os.startfile(path)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        import subprocess

        subprocess.run(["open", str(path)], check=False)
    else:
        print("Авто-открытие поддерживается только на Windows и macOS.")


@contextlib.contextmanager
def suppress_stderr():
    with contextlib.redirect_stderr(io.StringIO()):
        yield


def main():
    ensure_directories()

    data_files = list_files(DATA_DIR, (".csv", ".json"))
    template_files = list_files(TEMPLATES_DIR, (".html", ".htm"))

    if not data_files:
        print("Нет файлов данных в директории /data.")
        return
    if not template_files:
        print("Нет HTML-шаблонов в директории /templates.")
        return

    data_names = [p.name for p in data_files]
    template_names = [p.name for p in template_files]

    print_menu("Доступные файлы данных:", data_names)
    data_name = auto_select(data_names, "файл данных")
    data_path = DATA_DIR / data_name

    print_menu("Доступные шаблоны:", template_names)
    template_name = auto_select(template_names, "HTML-шаблон")
    template_path = TEMPLATES_DIR / template_name

    if data_path.suffix.lower() == ".csv":
        records = read_csv_file(data_path)
    else:
        records = read_json_file(data_path)

    if not records:
        print("Файл данных пуст или не содержит записей.")
        return

    invoice_key = detect_invoice_key(records)
    if not invoice_key:
        print("Не найдено поле invoice id в данных.")
        return

    invoice_ids = list_invoice_ids(records, invoice_key)
    if not invoice_ids:
        print("Нет доступных invoice id.")
        return

    print_menu("Доступные чеки (invoice id):", invoice_ids)
    invoice_id = auto_select(invoice_ids, "invoice id")

    record = find_record_by_invoice(records, invoice_key, invoice_id)
    if record is None:
        print("Не удалось найти запись по выбранному invoice id.")
        return

    template_text = template_path.read_text(encoding="utf-8")
    html_text = build_html(template_text, record)

    with suppress_stderr():
        from weasyprint import HTML

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"invoice_{invoice_id}.pdf"
    with suppress_stderr():
        HTML(string=html_text, base_url=str(template_path.parent)).write_pdf(
            str(output_path)
        )

    print(f"PDF сохранен: {output_path}")
    open_pdf(output_path)


if __name__ == "__main__":
    main()
