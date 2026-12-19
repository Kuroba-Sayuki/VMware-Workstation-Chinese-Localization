"""Reproduce the tested 26H2 text catalog offline from user-supplied inputs."""
import argparse
import hashlib
import json
import re
from pathlib import Path

HASHES = {
    "zh": "1b0d67ec612c1ee3999d6e739363e191654f02bb699cad9d4868eb72fd526c7d",
    "es": "c1fe9af4e65c21a5f45bb30d55af36d68bfea4132bbb6527681e70850d482241",
    "fr": "925fb41af791952c70a1b733cc0961198cfeb66cd67124ab6282efc0b1f1ec16",
}
EXPECTED = "cb5c98bd5fcdcae39467f87fff952ebba32bfab3ff106cba3411c700c838c255"


def catalog(path, lang):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HASHES[lang]:
        raise ValueError(f"{lang} 输入文件版本或内容不匹配: {path}")
    result = {}
    for line in data.decode("utf-8").splitlines():
        if not line:
            continue
        match = re.fullmatch(r'([A-Za-z0-9_.-]+) = "(.*)"', line)
        if not match or match[1] in result:
            raise ValueError(f"{lang} 存在重复键或格式错误")
        result[match[1]] = match[2]
    return result


def build(src, patch):
    old = src["zh"]
    current = src["es"]
    changes = patch["translations"].copy()
    for key, (lang, source_key) in patch["copy"].items():
        changes[key] = src[lang][source_key]
    for key in patch["guest"]:
        name = current[key].replace("\u00a0", " ")
        for phrase in ("(ARM de 64 bits)", "(64 bits) Arm", "de 64 bits para Arm"):
            name = name.replace(phrase, "(ARM 64 位)")
        changes[key] = name.replace("(64 bits)", "(64 位)")
    for key in patch["formats"]:
        changes[key] = old[key].replace("$Id", "$I64d")
    for key in patch["usb"]:
        changes[key] = old[key].replace("USB 3.1", "USB 3.2")

    skip = set(patch["skip"])
    lines = []
    for key in current:
        if key in skip:
            continue
        value = changes[key] if key in changes else old[key]
        lines.append(f'{key} = "{value}"\r\n')
    data = "".join(lines).encode("utf-8")
    if len(lines) != 7038 or hashlib.sha256(data).hexdigest() != EXPECTED:
        raise ValueError("生成结果与实测版不一致，已停止写入")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zh", required=True, type=Path, help="17.6.4 原装简中 vmware.vmsg")
    parser.add_argument("--messages", required=True, type=Path, help="26H2 messages 目录")
    parser.add_argument("--out", required=True, type=Path, help="新的本地输出文件")
    args = parser.parse_args()
    src = {"zh": catalog(args.zh, "zh")}
    for lang in ("es", "fr"):
        src[lang] = catalog(args.messages / lang / "vmware.vmsg", lang)
    patch = json.loads(Path(__file__).with_name("delta.json").read_text(encoding="utf-8"))
    data = build(src, patch)
    with args.out.open("xb") as dest:
        dest.write(data)
    print(f"7038 keys, SHA-256 {EXPECTED}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as exc:
        raise SystemExit(str(exc))
