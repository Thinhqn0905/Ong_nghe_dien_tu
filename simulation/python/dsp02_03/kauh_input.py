"""Đối chiếu WAV KAUH v3 với ZIP và bảng chú giải của nguồn."""

from hashlib import sha256
from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
from scipy.io import wavfile


ZIP_NAME = "jwyy9np4gv-3.zip"
ZIP_SHA = "346e852fc3c3ba14e1083d150866f82ec1c0023fe26202b4b6df5951fb9613cb"
ANNOTATION = "Data annotation.xlsx"
DOI = "https://doi.org/10.17632/jwyy9np4gv.3"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
AUTHORS = "Mohammad Fraiwan, Luay Fraiwan, Basheer Khassawneh, Ali Ibnian"
PAIRS = ((102, 1), (89, 62), (99, 36), (72, 19))
CASES = tuple(f"kauh_DP{i}" for pair in PAIRS for i in pair)
SOURCE_SCALE = 0.5


def annotation_rows(raw):
    # Đọc Sheet1 theo cấu trúc XLSX của bản v3.
    with ZipFile(BytesIO(raw)) as book:
        strings = ["".join(item.itertext()).strip()
                   for item in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    rows = {}
    for row in sheet.findall(".//{*}row"):
        number = row.attrib["r"]
        if not 1 <= int(number) <= 113:
            continue
        cells = {cell.attrib["r"]: cell for cell in row}
        fields = []
        for column in "ABCDE":
            cell = cells[f"{column}{number}"]
            value = cell.findtext("{*}v")
            fields.append(strings[int(value)] if cell.get("t") == "s" else value.strip())
        rows[int(number)] = fields
    if rows.pop(1) != ["Age", "Gender", "Location", "Sound type", "Diagnosis"]:
        raise ValueError("Cột chú giải KAUH ngoài cấu trúc v3")
    return rows


def records(root, inputs, file_entry):
    archive = root / ZIP_NAME
    annotation = root / ANNOTATION
    inputs.extend((file_entry(archive), file_entry(annotation)))
    if inputs[-2]["sha256"] != ZIP_SHA:
        raise ValueError("SHA256 ZIP KAUH v3 không khớp")
    workbook = annotation.read_bytes()
    with ZipFile(archive) as bundle:
        if workbook != bundle.read(ANNOTATION):
            raise ValueError("Bảng chú giải khác bản trong ZIP KAUH v3")
        audio_zip = BytesIO(bundle.read("Audio Files.zip"))
    rows = annotation_rows(workbook)
    with ZipFile(audio_zip) as audio:
        for case in CASES:
            prefix = case.removeprefix("kauh_")
            name, = (name for name in audio.namelist() if name.startswith(f"{prefix}_"))
            path = root / "Audio_Files" / name
            raw = path.read_bytes()
            digest = sha256(raw).hexdigest()
            inputs.append({"path": path.as_posix(), "sha256": digest})
            if raw != audio.read(name):
                raise ValueError(f"WAV khác bản trong ZIP: {name}")
            diagnosis, sound, location, age, gender = map(str.strip, path.stem.split("_", 1)[1].split(","))
            matches = [row for row, fields in rows.items() if fields == [age, gender, location, sound, diagnosis]]
            if len(matches) != 1:
                raise ValueError(f"Nhãn WAV không khớp duy nhất một hàng chú giải: {name}")
            fs, pcm = wavfile.read(BytesIO(raw))
            if fs != 4000 or pcm.ndim != 1 or pcm.dtype != np.int16 or pcm.size < 15 * fs:
                raise ValueError(f"WAV phải là PCM16 mono 4 kHz, ít nhất 15 s: {name}")
            yield case, raw, pcm, {
                "dataset": "KAUH / Mendeley Data v3", "doi": DOI, "authors": AUTHORS,
                "license": LICENSE, "acquisition_hardware": "3M Littmann 3200",
                "source_export_mode": "Diaphragm (D)",
                "original_filename": name, "original_sha256": digest,
                "annotation_sheet": "Sheet1", "annotation_row": matches[0],
                "diagnosis": diagnosis, "sound_type": sound, "location": location,
                "age_years": int(age), "gender": gender, "group": "Normal" if diagnosis == "N" else "Pathology",
                "wav_fs_hz": fs, "wav_nyquist_hz": fs / 2, "wav_duration_s": pcm.size / fs,
                "wav_channels": 1, "wav_encoding": "PCM16", "wav_frames": pcm.size,
                "native_pcm_rail_samples": int(np.count_nonzero((pcm == -32768) | (pcm == 32767))),
            }
