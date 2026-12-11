"""Strict backport of upstream PRs 5559 + 5616 onto the pinned RC3 archive.
Retain upstream patches unmodified for attribution; reject ambiguous contexts.
"""
import hashlib
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1]).resolve()
patchdir = pathlib.Path(__file__).resolve().parent
loader = "crates/larp-loader/src/"
module = loader + "console_insn/insertq_thunk.rs"
base_hashes = {
    loader + "console_insn.rs": "0592ce26ff8720df7998745e8c6f6d1991f5224cb100fd488a96fd596ee6fc85",
    loader + "crash.rs": "d9f14d33e6217741a6b9c3bdddad53df4f7cf06b8b06f7c02234034bc98e151b",
}
allowed = set(base_hashes) | {module}
contents = {}
for name, digest in base_hashes.items():
    data = (root / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit(f"Unexpected base file SHA256: {name}")
    contents[name] = data.decode("utf-8").splitlines()
if (root / module).exists():
    raise SystemExit("Expected a new thunk module")
contents[module] = []

for number in (5559, 5616):
    lines = (patchdir / f"upstream-{number}.patch").read_text(encoding="utf-8").splitlines()
    name = None
    i = 0
    count = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("diff --git "):
            name = line.split(" b/", 1)[1]
            if name not in allowed and name != "docs/environment-variables.md":
                raise SystemExit(f"Unexpected patch file: {name}")
        elif line.startswith("@@ "):
            m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
            if not m:
                raise SystemExit(f"Bad hunk header: {line}")
            old_count = int(m.group(2) or 1)
            new_count = int(m.group(4) or 1)
            i += 1
            old, new = [], []
            while i < len(lines) and not lines[i].startswith(("@@ ", "diff --git ")):
                entry = lines[i]
                if not entry or entry[0] not in " +-":
                    raise SystemExit(f"Invalid patch line in {name}")
                if entry[0] in " -":
                    old.append(entry[1:])
                if entry[0] in " +":
                    new.append(entry[1:])
                i += 1
            if len(old) != old_count or len(new) != new_count:
                raise SystemExit(f"Bad hunk size in {name}")
            if name in allowed:
                body = contents[name]
                if not old:
                    matches = [0] if not body and name == module else []
                else:
                    matches = [pos for pos in range(len(body) - len(old) + 1)
                               if body[pos:pos + len(old)] == old]
                if len(matches) != 1:
                    raise SystemExit(f"PR {number}: {name}, {line}, exact matches={len(matches)}")
                pos = matches[0]
                body[pos:pos + len(old)] = new
                count += 1
                print(f"PR {number}: {name}, exact context at line {pos + 1}")
            continue
        i += 1
    if count != {5559: 6, 5616: 11}[number]:
        raise SystemExit(f"PR {number}: unexpected applied hunk count {count}")

text = "\n".join(contents[module]) + "\n"
old = "let on = std::env::var_os(SWITCH).is_none() || larp_core::switch::on(SWITCH);"
if text.count(old) != 1:
    raise SystemExit("Unexpected upstream switch implementation")
# Require explicit 1 (not an unknown word interpreted as on).
text = text.replace(old, 'let on = std::env::var(SWITCH).is_ok_and(|value| value.trim() == "1");')
text = text.replace("Reads [`SWITCH`] once: on unless it says off.", "Reads [`SWITCH`] once: on only with explicit 1.")
contents[module] = text.splitlines()
for name, lines in contents.items():
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    print(f"Written {name}: {hashlib.sha256(target.read_bytes()).hexdigest()}")
