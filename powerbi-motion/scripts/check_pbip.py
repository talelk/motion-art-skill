"""Check local PBIP links in a ZIP or extracted folder without running report code."""
import argparse
import json
import posixpath
import re
import stat
import sys
from contextlib import ExitStack
from pathlib import Path, PureWindowsPath
from zipfile import BadZipFile, ZipFile

LIMIT = 16 * 1024 * 1024
STRING = re.compile(r'"(?:[^"]|"")*"')
UDF_LEVEL = 1702  # DAX user-defined functions need at least this model compatibility level


def require(condition, message):
    if not condition:
        raise ValueError(message)


def join(base, path):
    require(isinstance(path, str) and path and not PureWindowsPath(path).anchor
            and "\\" not in path and ":" not in path, f"Expected a relative path with forward slashes, got {path!r}")
    name = posixpath.normpath(posixpath.join(base, path))
    require(name != ".." and not name.startswith("../"), f"Path escapes package: {name}")
    return name


def inventory(target, stack):
    if target.is_dir():
        for p in target.rglob("*"):
            require(not p.is_symlink(), f"Unexpected symlink: {p.name}")
            if p.is_file():
                yield p.relative_to(target).as_posix(), p.stat().st_size, p.read_bytes
    else:
        archive = stack.enter_context(ZipFile(target))
        for info in archive.infolist():
            name = info.filename.rstrip("/")
            require(join("", name) == name and not stat.S_ISLNK(info.external_attr >> 16),
                    f"Non-portable ZIP entry: {name}")
            if not info.is_dir():
                yield name, info.file_size, lambda i=info: archive.read(i)


def check(target):
    with ExitStack() as stack:
        files, folded = {}, {}
        for name, size, read in inventory(target, stack):
            key = name.casefold()
            require(key not in folded, f"Duplicate or case collision: {name}")
            folded[key] = name
            files[name] = (size, read)
        require(files, "Empty package")

        def need(name):
            if name not in files:
                matches = [f for f in files if f.split("/")[-1].casefold() == name.split("/")[-1].casefold()]
                raise ValueError(f"Missing {name}. Other locations: {matches[:4]}")
            require(files[name][0] > 0, f"Empty file: {name}")

        def load(name):
            need(name)
            size, read = files[name]
            require(size <= LIMIT, f"Metadata exceeds 16 MiB. Inspect separately: {name}")
            try:
                obj = json.loads(read().decode("utf-8-sig"))
            except ValueError as exc:
                raise ValueError(f"{name}: {exc}") from exc
            require(isinstance(obj, dict), f"Expected object in {name}")
            return obj

        def text(name):
            need(name)
            size, read = files[name]
            require(size <= LIMIT, f"Metadata exceeds 16 MiB. Inspect separately: {name}")
            return read().decode("utf-8-sig")

        def check_functions(model):
            """Reject DAX functions in a model whose compatibility level cannot hold them."""
            if join(model, "model.bim") in files:
                bim = load(join(model, "model.bim"))
                count = len(bim.get("model", {}).get("functions", []))
                level = bim.get("compatibilityLevel", 0)
            else:
                root = join(model, "definition") + "/"
                count = sum(len(re.findall(r"^function\s", text(f), re.M))
                            for f in files if f.startswith(root) and f.endswith(".tmdl"))
                found = re.search(r"^\s*compatibilityLevel:\s*(\d+)", text(root + "database.tmdl"), re.M)
                level = int(found[1]) if found else 0
            require(not count or level >= UDF_LEVEL,
                    f"{model} defines {count} DAX functions but has compatibility level {level or 'unset'}. "
                    f"Functions need {UDF_LEVEL} or higher")
            if count:
                print(f"Functions {model} -> {count} at compatibility level {level}")

        def check_text(model):
            """Mistakes Power BI shows only after opening: coded accents, unquoted accented tables, a bare & in SVG, an apostrophe inside a name, an empty relationships file."""
            root, found = join(model, "definition") + "/", []
            for f in sorted(f for f in files if f.startswith(root) and f.endswith(".tmdl")):
                if files[f][0] > LIMIT:
                    print(f"REVIEW | {f} exceeds 16 MiB, inspect its text separately")
                    continue
                for number, line in enumerate(text(f).splitlines(), 1):
                    place, strings = f"{f.split('/')[-1]}:{number}", STRING.findall(line)
                    if line.lstrip().startswith("{") and re.search(r"\\u[0-9a-fA-F]{4}", line):
                        found.append(f"{place} holds a \\u code. Power Query shows it as it is, write the letter itself")
                    if re.search(r"</?[a-z]", line) and any(re.search(r"</?[a-z]", x) and re.search(r"&(?!#?\w+;)", x) for x in strings):
                        found.append(f"{place} has a bare & in SVG text, write &amp;")
                    name = re.match(r"\s*(?:measure|column|table|partition) '(.*)", line)
                    if name and not re.match(r"(?:[^']|'')*'\s*(?:=|$)", name[1]):
                        found.append(f"{place} has a single apostrophe inside a name, double it")
                    if re.match(r"\s*measure\s", line):
                        bare = {t for t in re.findall(r"(?<![\w'\"\]])([^\W\d]\w*)\[", STRING.sub('""', line)) if not t.isascii()}
                        if bare:
                            found.append(f"{place} uses {sorted(bare)} without quotes")
            require(not found, "; ".join(found[:8]) + (f"; and {len(found) - 8} more" if len(found) > 8 else ""))

        def report(pbir):
            root = posixpath.dirname(pbir)
            ds = load(pbir)["datasetReference"]
            if "byPath" in ds:
                model = join(root, ds["byPath"]["path"])
                load(join(model, "definition.pbism"))
                if join(model, "model.bim") in files:
                    need(join(model, "model.bim"))
                else:
                    need(join(model, "definition/database.tmdl"))
                    need(join(model, "definition/model.tmdl"))
                check_functions(model)
                check_text(model)
                model_status = model
            elif "byConnection" in ds:
                model_status = "external connection, access unverified"
            else:
                raise ValueError(f"Unsupported datasetReference in {pbir}")
            if join(root, "report.json") in files:
                need(join(root, "report.json"))
                print(f"Legacy report {pbir} -> {model_status}")
                return
            base = join(root, "definition")
            metadata = load(join(base, "report.json"))
            pages = join(base, "pages")
            page_index = load(join(pages, "pages.json"))
            order = page_index["pageOrder"]
            require(order and len(order) == len(set(order)), f"Empty or repeated page IDs in {pages}")
            require(page_index.get("activePageName", order[0]) in order, f"Invalid active page in {pages}")
            visuals = 0
            for pid in order:
                folder = join(pages, pid)
                require(load(join(folder, "page.json"))["name"] == pid, f"Page ID mismatch in {folder}")
                for file in files:
                    if file.startswith(folder + "/visuals/") and file.endswith("/visual.json"):
                        item = load(file)
                        require(item["name"] == file.split("/")[-2], f"Visual ID mismatch in {file}")
                        visuals += 1
            for resource in metadata.get("resourcePackages", []):
                if resource.get("type") == "CustomVisual":
                    folder = join(root, "CustomVisuals/" + resource["name"])
                    manifest = load(join(folder, "package.json"))
                    for src in manifest["resources"]:
                        need(join(folder, src["file"]))
            print(f"Report {pbir} -> {model_status} | {len(order)} pages | {visuals} visual files")

        projects = sorted(f for f in files if f.endswith(".pbip"))
        reports = sorted(f for f in files if f.endswith("/definition.pbir") or f == "definition.pbir")
        require(projects or reports, "No .pbip or definition.pbir entry point found")
        linked = set()
        for project in projects:
            pointers = [art["report"]["path"] for art in load(project)["artifacts"] if "report" in art]
            require(pointers, f"No report pointer in {project}")
            for pointer in pointers:
                pbir = join(join(posixpath.dirname(project), pointer), "definition.pbir")
                print(f"Project {project} -> {pbir}")
                need(pbir)
                linked.add(pbir)
        for pbir in reports:
            if pbir not in linked:
                print("Direct PBIR entry point only")
            report(pbir)
        print(f"PASS | links and selected metadata only | longest relative path {max(map(len, files))} chars")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="Project ZIP or common root of report and model folders")
    try:
        check(parser.parse_args().package)
    except (OSError, KeyError, ValueError, TypeError, AttributeError, BadZipFile, RuntimeError) as exc:
        sys.exit(f"FAIL | {exc}")
