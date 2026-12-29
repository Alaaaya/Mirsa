"""Keep normal app releases independent from the bootstrap Setup channel."""
import copy
import io
import json
import plistlib
import re
import zipfile
from normal_entry import normal_entry

ARABIC = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]")
LATIN = re.compile(r"[A-Za-z]")
REQUIRED_NOTE_LANGS = ("ar", "en", "kmr", "ckb")


def _notes_from_markdown(version, body):
    """Derive releaseNotes from a human-written Markdown release body.

    Release bodies used to be a JSON object, but recent releases (3.3.1 and
    later) are bilingual Markdown: Arabic first, English second, separated by
    either a horizontal rule line or a blank line. Only ar/en exist in that
    text, so the Kurdish slots fall back to English instead of crashing sync.
    """
    text = (body or "").strip()
    ar = en = ""
    if text:
        parts = re.split(r"(?m)^\s*-{3,}\s*$", text, maxsplit=1)
        if len(parts) == 2 and parts[0].strip() and parts[1].strip():
            ar, en = parts[0].strip(), parts[1].strip()
        else:
            paragraphs = re.split(r"\n\s*\n", text)
            split = next(
                (i for i, p in enumerate(paragraphs)
                 if p.strip() and not ARABIC.search(p) and LATIN.search(p)),
                None,
            )
            if split is not None:
                ar = "\n\n".join(p.strip() for p in paragraphs[:split] if p.strip())
                en = "\n\n".join(p.strip() for p in paragraphs[split:] if p.strip())
            elif ARABIC.search(text):
                ar = text
            else:
                en = text
    if not ar and not en:
        # Empty or metadata-less release body: still produce usable notes.
        ar = "مرسى " + version
        en = "Mirsa " + version
    ar = ar or en
    en = en or ar
    notes = {"ar": ar, "en": en, "kmr": en, "ckb": en}
    return notes


def release_metadata(version, body):
    """Read the release metadata JSON body, falling back to Markdown notes."""
    raw = body if isinstance(body, str) else ""
    try:
        parsed = json.loads(raw)
    except ValueError:
        parsed = None
    if isinstance(parsed, dict):
        metadata = parsed
        raw_notes = metadata.get("releaseNotes")
        notes = dict(raw_notes) if isinstance(raw_notes, dict) else {}
    else:
        metadata = {}
        notes = _notes_from_markdown(version, raw)
    fallback = _notes_from_markdown(version, raw)
    for lang in REQUIRED_NOTE_LANGS:
        value = notes.get(lang)
        if not (isinstance(value, str) and value.strip()):
            notes[lang] = fallback[lang]
    metadata["releaseNotes"] = notes
    return metadata


def latest_normal(setup, release, ipa):
    assert not release.get("draft") and not release.get("prerelease")
    version = release["tag_name"]
    assert len(version.split(".")) in (2, 3) and all(n.isdigit() for n in version.split("."))
    assert tuple(map(int, version.split("."))) >= tuple(map(int, setup["version"].split(".")))
    metadata = release_metadata(version, release.get("body"))
    notes = metadata["releaseNotes"]
    assert all(isinstance(v, str) and v.strip() for v in notes.values())
    assert {"ar", "en", "kmr", "ckb"}.issubset(notes)
    with zipfile.ZipFile(io.BytesIO(ipa)) as archive:
        assert archive.testzip() is None
        path = next(n for n in archive.namelist() if n.startswith("Payload/") and n.count("/") == 2 and n.endswith("/Info.plist"))
        info = plistlib.loads(archive.read(path))
    template = copy.deepcopy(setup)
    template.update(version=version, versionDate=release["published_at"])
    current = template["versions"][0]
    current.update(version=version, buildVersion=str(info["CFBundleVersion"]), date=release["published_at"], releaseNotes=notes)
    entry = normal_entry(template, release, ipa)
    # The bootstrap app can stay on an older version. Its corresponding source
    # must never be advertised as source for a newer independent normal release.
    for container in (entry, entry["versions"][0]):
        for key in ("sourceURL", "sourceSHA256", "license"):
            container.pop(key, None)
    if any(key in metadata for key in ("sourceURL", "sourceSHA256", "license")):
        source_url = metadata["sourceURL"]
        source_sha = metadata["sourceSHA256"]
        assert source_url.startswith(
            "https://github.com/Alaaaya/Mirsa-iOS/releases/download/" + version + "/"
        ), "Corresponding source must belong to this normal release"
        assert re.fullmatch(r"[0-9a-f]{64}", source_sha), "Invalid source digest"
        assert metadata["license"] == "GPL-3.0"
        for container in (entry, entry["versions"][0]):
            container.update(sourceURL=source_url, sourceSHA256=source_sha)
        entry["license"] = metadata["license"]
    return entry
