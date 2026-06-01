---
name: split-pdf-by-size
description: Split a PDF file into multiple smaller parts, each under a specified file size limit. Use this skill whenever the user wants to break a large PDF into chunks by file size — for example, to fit under an upload limit, email attachment cap, or API constraint. Trigger on phrases like "split PDF", "break PDF into parts", "PDF too large", "PDF under X MB", "chunk PDF", or any request to divide a PDF file by size. Always use this skill when a PDF splitting task involves a file size target, even if the user just says something like "my PDF is too big to upload".
---

# Split PDF by Size

Splits a PDF into multiple parts, each under a specified file-size limit. Useful when a PDF is too large to upload, email, or submit to a service with a file-size cap.

## How it works

The script adds pages one-by-one to a chunk, checks the in-memory size after each addition, and flushes to disk whenever the next page would push the chunk over the limit. Output files are named `<original_name>_part1.pdf`, `<original_name>_part2.pdf`, etc., saved alongside the input file.

## When to use the bundled script

Always use `scripts/split_pdf_by_size.py` rather than writing splitting logic from scratch. It handles the size-checking correctly and produces clean output.

## Quickstart

```bash
pip install pypdf --break-system-packages --quiet

python scripts/split_pdf_by_size.py <input.pdf> --max-mb <limit>
```

**Parameters:**
- `input_path` — path to the PDF to split (required)
- `--max-mb` — max size per output chunk in MB (default: `25`)

**Example:**
```bash
python scripts/split_pdf_by_size.py report.pdf --max-mb 10
```
This splits `report.pdf` into `report_part1.pdf`, `report_part2.pdf`, etc., each ≤ 10 MB.

## Step-by-step workflow

1. **Identify inputs.** Ask the user for:
   - The PDF file path (or accept an uploaded file)
   - The desired max chunk size in MB — if not specified, default to **25 MB** and confirm with the user before running

2. **Copy the uploaded file** (if applicable) to a working directory under `/home/claude/` so it's writable.

3. **Install dependency** (if not already present):
   ```bash
   pip install pypdf --break-system-packages --quiet
   ```

4. **Run the script:**
   ```bash
   python /path/to/scripts/split_pdf_by_size.py "<input_path>" --max-mb <limit>
   ```

5. **Copy outputs** to `/mnt/user-data/outputs/` and present them to the user with `present_files`.

6. **Report results:** Tell the user how many parts were created and the file size of each.

## Edge cases to handle

- **File already under the limit:** Check size first. If `os.path.getsize(input) <= max_mb * 1024 * 1024`, inform the user — no splitting needed.
- **Single-page PDF too large:** A single page may exceed `max_mb` on its own (e.g. a page with a huge embedded image). In this case, the page will be output alone as its own part. Warn the user that you cannot split within a page.
- **File not found:** Show a clear error and ask the user to re-upload or correct the path.
- **Very small `--max-mb` values:** If the user asks for chunks under ~1 MB and the PDF has large pages, warn them the result may have many single-page parts or some parts that exceed the limit.

## Notes

- `pypdf` is the correct library — **not** `PyPDF2` (deprecated).
- The script checks chunk size using an in-memory buffer (`io.BytesIO`) after each page is added. This is accurate but means large PDFs may be slow to split — set expectations if the input is 100+ MB.
- Output files land next to the input by default. If the input is in a read-only directory (e.g. `/mnt/user-data/uploads/`), copy the file to `/home/claude/` first, then run the script.
