
"""Convert a Kaggle Spotify lyrics CSV into MusicGuide JSONL corpus.

Usage:
    python scripts/build_corpus.py data/raw/spotify_lyrics.csv

    python scripts/build_corpus.py data/raw/spotify_lyrics.csv --limit 1000

    python scripts/build_corpus.py data/raw/spotify_lyrics.csv \
        --output data/corpus.jsonl
"""

import argparse
import csv
import json
import re
from pathlib import Path


ALIASES = {
    "title": (
        "title",
        "track_name",
        "song",
        "track",
        "name",
        "sname",
    ),
    "artist": (
        "artist",
        "artists",
        "artist_name",
        "artist(s)_name",
        "track_artist",
    ),
    "text": (
        "text",
        "lyrics",
        "lyric",
        "track_lyrics",
        "lyric_text",
    ),
    "id": (
        "id",
        "track_id",
        "song_id",
        "spotify_id",
    ),
}


def normalize(value: str) -> str:
    """Normalize CSV column names and text identifiers."""
    return re.sub(r"[\W_]+", "", (value or "").strip().lower())


def find_column(fieldnames, aliases):
    """Find a CSV column using a list of possible names."""
    lookup = {
        normalize(name): name
        for name in (fieldnames or [])
    }

    for alias in aliases:
        column = lookup.get(normalize(alias))

        if column:
            return column

    return None


def main():
    parser = argparse.ArgumentParser(
        description="Build MusicGuide JSONL corpus from Kaggle CSV"
    )

    parser.add_argument(
        "csv_path",
        help="Path to downloaded Kaggle CSV",
    )

    parser.add_argument(
        "--output",
        default="data/corpus.jsonl",
        help="Output JSONL path",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=1000,
        help="Maximum number of valid songs",
    )

    args = parser.parse_args()

    source = Path(args.csv_path)

    if not source.is_file():
        raise SystemExit(f"CSV file not found: {source}")

    if args.limit < 1:
        raise SystemExit("--limit must be greater than zero")

    output = []
    seen_tracks = set()
    seen_ids = set()

    with source.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as handle:

        sample = handle.read(8192)
        handle.seek(0)

        try:
            dialect = csv.Sniffer().sniff(
                sample,
                delimiters=",;\t",
            )
        except csv.Error:
            dialect = csv.excel

        reader = csv.DictReader(
            handle,
            dialect=dialect,
        )

        columns = {
            key: find_column(
                reader.fieldnames,
                aliases,
            )
            for key, aliases in ALIASES.items()
        }

        missing = [
            key
            for key in ("title", "artist", "text")
            if not columns[key]
        ]

        if missing:
            available = ", ".join(
                reader.fieldnames or []
            )

            raise SystemExit(
                "Required columns not found: "
                + ", ".join(missing)
                + f". Available columns: {available}. "
                "Update ALIASES to match the dataset."
            )

        for row in reader:
            title = (
                row.get(columns["title"]) or ""
            ).strip()

            artist = (
                row.get(columns["artist"]) or ""
            ).strip()

            lyrics = (
                row.get(columns["text"]) or ""
            ).strip()

            if not title or not artist or not lyrics:
                continue

            identity = (
                normalize(title),
                normalize(artist),
            )

            if identity in seen_tracks:
                continue

            seen_tracks.add(identity)

            source_id = ""

            if columns["id"]:
                source_id = (
                    row.get(columns["id"]) or ""
                ).strip()

            doc_id = source_id or str(len(output) + 1)

            if doc_id in seen_ids:
                doc_id = f"{doc_id}_{len(output) + 1}"

            seen_ids.add(doc_id)

            output.append({
                "id": str(doc_id),
                "title": title,
                "artist": artist,
                "text": lyrics,
            })

            if len(output) >= args.limit:
                break

    if not output:
        raise SystemExit(
            "No valid songs found. Check CSV columns and contents."
        )

    destination = Path(args.output)
    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with destination.open(
        "w",
        encoding="utf-8",
        newline="\n",
    ) as handle:

        for item in output:
            handle.write(
                json.dumps(
                    item,
                    ensure_ascii=False,
                ) + "\n"
            )

    print(
        f"Successfully saved {len(output)} songs "
        f"to {destination}"
    )

    if len(output) < args.limit:
        print(
            f"WARNING: requested {args.limit} songs, "
            f"but only {len(output)} valid unique songs "
            "were found."
        )


if __name__ == "__main__":
    main()
