"""
Split a PDF into parts, each under a specified file size.

Usage:
    python split_pdf_by_size.py <input_path> [--max-mb <MB>]

Arguments:
    input_path      Path to the PDF file to split
    --max-mb        Maximum size in MB per output chunk (default: 25)

Output:
    Saves parts as <base_name>_part1.pdf, <base_name>_part2.pdf, etc.
    in the same directory as the input file.
"""

import argparse
import io
import os
from pypdf import PdfReader, PdfWriter


def split_pdf_by_size(input_path: str, max_mb: float = 25.0) -> list[str]:
    """
    Split a PDF into chunks, each no larger than max_mb megabytes.

    Returns a list of output file paths created.
    """
    max_bytes = max_mb * 1024 * 1024
    reader = PdfReader(input_path)
    base_name = os.path.splitext(input_path)[0]

    output_paths = []
    part = 1
    writer = PdfWriter()
    pages_in_chunk = []

    for page in reader.pages:
        pages_in_chunk.append(page)
        writer.add_page(page)

        # Check current chunk size in memory
        buf = io.BytesIO()
        writer.write(buf)
        size = buf.tell()

        if size >= max_bytes:
            # The last page pushed us over — save without it
            writer = PdfWriter()
            for p in pages_in_chunk[:-1]:
                writer.add_page(p)

            out_path = f"{base_name}_part{part}.pdf"
            with open(out_path, "wb") as f:
                writer.write(f)
            actual_mb = os.path.getsize(out_path) / 1024 / 1024
            print(f"Saved: {out_path} ({actual_mb:.1f} MB)")
            output_paths.append(out_path)

            # Start next chunk with the page that pushed us over
            part += 1
            writer = PdfWriter()
            writer.add_page(page)
            pages_in_chunk = [page]

    # Save whatever remains
    if pages_in_chunk:
        out_path = f"{base_name}_part{part}.pdf"
        with open(out_path, "wb") as f:
            writer.write(f)
        actual_mb = os.path.getsize(out_path) / 1024 / 1024
        print(f"Saved: {out_path} ({actual_mb:.1f} MB)")
        output_paths.append(out_path)

    return output_paths


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Split a PDF into size-limited chunks."
    )
    parser.add_argument("input_path", help="Path to the input PDF file")
    parser.add_argument(
        "--max-mb",
        type=float,
        default=25.0,
        help="Maximum size in MB per output chunk (default: 25)",
    )
    args = parser.parse_args()

    if not os.path.isfile(args.input_path):
        raise FileNotFoundError(f"Input file not found: {args.input_path}")

    total_mb = os.path.getsize(args.input_path) / 1024 / 1024
    print(f"Input: {args.input_path} ({total_mb:.1f} MB total)")
    print(f"Splitting into chunks of up to {args.max_mb} MB...\n")

    parts = split_pdf_by_size(args.input_path, max_mb=args.max_mb)
    print(f"\nDone. Created {len(parts)} part(s).")
