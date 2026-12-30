"""Check the skills-only package. Optionally install it in a disposable Codex profile."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
from threading import Timer

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/model-council"
SKILLS = {"council", "challenge", "synthesis"}
SELECTOR = "model-council@zrozoom"


def check(ok, message):
    if not ok:
        raise SystemExit(message)


def check_header(header, name):
    """Check our two metadata fields, not arbitrary YAML. Codex checks discovery."""
    fields = {}
    block = False
    for line in header.splitlines()[1:]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if block and line.startswith(" "):
            fields["description"] += line.strip() + " "
            continue
        key, sep, value = line.partition(": ")
        check(sep and key in ("name", "description") and key not in fields,
              f"Invalid or duplicate metadata field in {name}")
        block = key == "description" and value.strip() in ("|", ">", "|-", ">-")
        fields[key] = "" if block else value.strip()
    check(fields.get("name") == name and fields.get("description", "").strip(),
          f"Invalid skill: {name}")


def check_files():
    expected = {"plugin.json"} | {f"skills/{name}/SKILL.md" for name in SKILLS}
    check(not PLUGIN.is_symlink(), "Unexpected plugin symlink")
    entries = list(PLUGIN.rglob("*"))
    check(not any(p.is_symlink() for p in entries), "Symlink inside plugin")
    paths = {p.relative_to(PLUGIN).as_posix() for p in entries if p.is_file()}
    check(paths == expected, f"Unexpected or missing package files: {paths ^ expected}")

    manifest = json.loads((PLUGIN / "plugin.json").read_text(encoding="utf-8"))
    catalog = ROOT / ".agents/plugins/marketplace.json"
    market = json.loads(catalog.read_text(encoding="utf-8"))
    check(len(market["plugins"]) == 1, "Expected one marketplace entry")
    entry = market["plugins"][0]
    check(entry["source"] == {"source": "local", "path": "./plugins/model-council"},
          "Marketplace must resolve to the local package")
    check(entry["policy"] == {"installation": "AVAILABLE"}, "Unexpected install policy")
    check(entry["name"] == manifest["name"], "Plugin names disagree")
    check(entry["name"] + "@" + market["name"] == SELECTOR, "Selector mismatch")
    check(manifest["version"] == "0.1.0", "Unexpected version")
    check(set(manifest["extensions"]) == {"com.openai"}, "Unknown extension")
    check(set(manifest["extensions"]["com.openai"]) == {"interface"},
          "Only presentation metadata is expected")
    for name in sorted(SKILLS):
        text = (PLUGIN / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        header, delimiter, body = text.partition("\n---\n")
        check(header.startswith("---\n") and delimiter and body.strip(), f"Empty skill: {name}")
        check_header(header, name)
    print("Package OK:", ", ".join(sorted(SKILLS)))


def check_codex():
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp) / "codex"
        home.mkdir()
        env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT", "LANG")
               if key in os.environ}
        env.update(HOME=tmp, USERPROFILE=tmp, CODEX_HOME=str(home), XDG_CONFIG_HOME=tmp,
                   TMPDIR=tmp, TEMP=tmp, TMP=tmp)

        def cli(*args):
            result = subprocess.run(["codex", "plugin", *args, "--json"], cwd=tmp,
                                    env=env, text=True, stdout=subprocess.PIPE,
                                    check=True, timeout=60)
            return json.loads(result.stdout)

        cli("marketplace", "add", str(ROOT))
        check(cli("add", SELECTOR)["pluginId"] == SELECTOR, "Installation failed")
        installed = cli("list", "--marketplace", "zrozoom")["installed"]
        check(any(p["pluginId"] == SELECTOR and p["enabled"] for p in installed),
              "Plugin is disabled")

        # Ask the host which skills it actually discovered. No conversation is started.
        requests = [
            {"id": 1, "method": "initialize", "params": {"clientInfo": {
                "name": "council_check", "title": "Council check", "version": "0.1.0"}}},
            {"method": "initialized"},
            {"id": 2, "method": "skills/list", "params": {"cwds": [tmp], "forceReload": True}},
        ]
        with subprocess.Popen(["codex", "app-server", "--listen", "stdio://"],
                              cwd=tmp, env=env, text=True, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as server:
            timer = Timer(60, server.kill)
            timer.start()

            def send(message):
                server.stdin.write(json.dumps(message) + "\n")
                server.stdin.flush()

            def receive(request_id):
                for line in server.stdout:
                    reply = json.loads(line)
                    if reply.get("id") == request_id:
                        check("result" in reply, f"Codex rejected request {request_id}")
                        return reply["result"]
                raise SystemExit("Codex stopped before returning a result")

            try:
                send(requests[0])
                receive(1)
                send(requests[1])
                send(requests[2])
                groups = receive(2)["data"]
            finally:
                server.stdin.close()
                try:
                    server.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    server.kill()
                finally:
                    timer.cancel()
        found = {s["name"] for group in groups for s in group["skills"]
                 if s.get("enabled") and s["name"].startswith("model-council:")}
        check(found == {"model-council:" + name for name in SKILLS},
              f"Unexpected Codex skills: {found}")
        print("Codex installation and discovery OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", action="store_true", help="also check a local Codex installation")
    args = parser.parse_args()
    check_files()
    if args.codex:
        check_codex()
