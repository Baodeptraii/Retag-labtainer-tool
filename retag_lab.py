"""Tamper test: change the student ID of a Labtainers .lab file.

Only rewrites .local/.email and the file/entry names. .seed and .watermark are
left untouched on purpose, so a grader that verifies them should flag the result.

Usage: python -I retag_lab.py <input.lab> <new_id> <output_dir>
"""
import io
import os
import sys
import zipfile

PREFIX = b"Foil click-happy students"


def rewrite_inner(data, old_id, new_id):
    src = zipfile.ZipFile(io.BytesIO(data))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            content = src.read(info.filename)
            if info.filename.endswith(".local/.email"):
                content = content.replace(old_id.encode(), new_id.encode())
            dst.writestr(info, content)
    return out.getvalue()


def main(path, new_id, out_dir):
    raw = open(path, "rb").read()
    start = raw.find(b"PK\x03\x04")
    prefix = raw[:start]
    base = os.path.basename(path)
    old_id, lab_name = base[: -len(".lab")].split(".", 1)

    src = zipfile.ZipFile(io.BytesIO(raw[start:]))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.endswith(".student.zip"):
                data = rewrite_inner(data, old_id, new_id)
                info.filename = info.filename.replace(old_id, new_id, 1)
            dst.writestr(info, data)

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "%s.%s.lab" % (new_id, lab_name))
    with open(out_path, "wb") as f:
        f.write(prefix + out.getvalue())
    print(out_path)


if __name__ == "__main__":
    main(*sys.argv[1:4])
