
import csv
import random
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

SOURCE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "songs_with_attributes_and_lyrics.csv"
)

OUTPUT = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "songs_random_sample.csv"
)

SAMPLE_SIZE = 10_000
RANDOM_SEED = 42


def main():
    rng = random.Random(RANDOM_SEED)

    selected = []
    seen = set()
    scanned = 0
    eligible = 0

    print(f"Исходный файл: {SOURCE}")

    if not SOURCE.exists():
        raise FileNotFoundError(
            f"CSV-файл не найден: {SOURCE}"
        )

    with SOURCE.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as source_file:

        reader = csv.DictReader(source_file)

        required_columns = {"id", "name", "artists", "lyrics"}

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError(
                f"Отсутствуют необходимые столбцы: {required_columns}"
            )

        fieldnames = reader.fieldnames

        for row in reader:
            scanned += 1

            title = (row.get("name") or "").strip()
            artist = (row.get("artists") or "").strip()
            lyrics = (row.get("lyrics") or "").strip()

            if not title or not artist or not lyrics:
                continue

            key = (
                " ".join(title.casefold().split()),
                " ".join(artist.casefold().split()),
            )

            if key in seen:
                continue

            seen.add(key)
            eligible += 1

            if len(selected) < SAMPLE_SIZE:
                selected.append(row)
            else:
                index = rng.randrange(eligible)

                if index < SAMPLE_SIZE:
                    selected[index] = row

    if not selected:
        raise ValueError("Не найдено подходящих композиций")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT.open(
        "w",
        encoding="utf-8-sig",
        newline="",
    ) as output_file:

        writer = csv.DictWriter(
            output_file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(selected)

    print("=" * 50)
    print("СЛУЧАЙНАЯ ВЫБОРКА СОЗДАНА")
    print("=" * 50)
    print(f"Обработано строк: {scanned}")
    print(f"Уникальных композиций: {eligible}")
    print(f"Попало в выборку: {len(selected)}")
    print(f"Файл: {OUTPUT}")
    print(f"Seed: {RANDOM_SEED}")


if __name__ == "__main__":
    main()
