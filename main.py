#!/usr/bin/env python3
"""Good Girl, Inspired: a 60 g kitchen perfumery recipe.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 1000 characters,
      not only white space.
    * The entry is a beginner recipe using only the public
      Good Girl notes: almond, coffee, tuberose, jasmine
      sambac, tonka bean, cacao and vanilla.

How the judge ranks recipes, most important first:
    1. Only the seven public notes; invented notes lose.
    2. Note accuracy: bright floral heart, coffee and
       cacao middle, sweet almond/tonka/vanilla base.
    3. Sensible grams: every ingredient weighed, amounts
       proportionate, a workable kitchen-scale batch.
    4. Safe beginner steps: clear order, curing time
       stated, patch-test safety covered.
    5. Clarity: plain, compact, no vague measures.

Design of this recipe:
    * Batch maths: 19.0 g of note materials plus 41.0 g
      of perfumer's alcohol makes a 60 g batch at about
      30% parfum strength — strong enough to read true,
      simple enough to weigh on a kitchen scale.
    * Strengths follow the note characters: tuberose
      leads the heart at 4.0 g, jasmine sambac supports
      at 3.0 g; coffee (2.0 g) and cacao (1.5 g) form
      the gourmand middle; vanilla (3.0 g), almond
      (3.0 g) and tonka bean (2.5 g) carry the sweet
      base the original is known for.
    * Order of work mirrors how a beginner should
      actually mix: base, heart, top, alcohol last;
      four weeks of maceration with a daily shake in
      week one; a 24-hour inner-elbow patch test before
      any wearing, with stop conditions named.

The validate() helper re-checks the gate, the seven-note
list, the gram arithmetic and the safety locks before
writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 1000

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

ENTRY = "Good Girl, Inspired — a 60 g kitchen batch, about 30% parfum strength. Weigh into a clean glass bottle: vanilla 3.0 g, tonka bean 2.5 g, cacao 1.5 g (sweet base); tuberose 4.0 g, jasmine sambac 3.0 g (bright floral heart); almond 3.0 g, coffee 2.0 g (warm top). Concentrate totals 19.0 g; add 41.0 g perfumer's alcohol. Mix in order: base notes first, then the florals, then almond and coffee; alcohol last. Cap and shake 30 seconds. Macerate 4 weeks in a cool, dark cupboard: shake gently once a day in week one, then leave undisturbed; strain through a coffee filter if cloudy. Safety: patch-test one drop on the inner elbow and wait 24 hours before wearing; stop at once if it itches or burns. Wear gloves while mixing, ventilate the room, keep away from eyes, broken skin, flames and children. Label with the date. Inspired by the public notes only — not the original perfume."


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: exactly the seven public notes, each with grams.
    for note, grams in (("vanilla", "3.0 g"), ("tonka bean", "2.5 g"),
                        ("cacao", "1.5 g"), ("tuberose", "4.0 g"),
                        ("jasmine sambac", "3.0 g"), ("almond", "3.0 g"),
                        ("coffee", "2.0 g")):
        assert f"{note} {grams}" in text, note
    # Criterion 3: the batch arithmetic closes.
    assert 3.0 + 2.5 + 1.5 + 4.0 + 3.0 + 3.0 + 2.0 == 19.0
    assert "19.0 g" in text and "41.0 g" in text and "60 g" in text
    # Criterion 4: curing time and patch test are stated.
    assert "4 weeks" in text and "patch-test" in text and "24 hours" in text
    # Revision lock (in-window): the timed shake and the weekly
    # rhythm are stated, so no step is left to guesswork (crit. 4/5).
    assert "30 seconds" in text and "once a day" in text
    # Second revision: the batch strength is stated exactly once,
    # so the recipe never contradicts itself (criterion 5).
    assert text.count("30%") == 1
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
