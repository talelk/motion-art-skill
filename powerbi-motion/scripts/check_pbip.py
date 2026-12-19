"""Check the links and the known mistakes of a PBIP project, in a ZIP or a folder, without running report code."""
import argparse
import json
import posixpath
import re
import stat
import sys
from contextlib import ExitStack
from pathlib import Path, PureWindowsPath
from zipfile import BadZipFile, ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets/desk"))
import rules  # noqa: E402

LIMIT = 16 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def join(base, path):
    require(isinstance(path, str) and path and not PureWindowsPath(path).anchor
            and "\\" not in path and ":" not in path, f"Expected a relative path with forward slashes, got {path!r}")
    name = posixpath.normpath(posixpath.join(base, path))
    require(name != ".." and not name.startswith("../"), f"Path escapes package: {name}")
    return name


class Package:
    """The files of a ZIP or folder by their path. Refuses names that Windows or an extraction could not hold."""

    def __init__(self, target, stack):
        self.files, folded = {}, {}
        for name, size, read in self._folder(target) if target.is_dir() else self._archive(target, stack):
            require(name.casefold() not in folded, f"Duplicate or case collision: {name}")
            folded[name.casefold()] = name
            self.files[name] = (size, read)
        require(self.files, "Empty package")

    @staticmethod
    def _folder(target):
        for p in target.rglob("*"):
            require(not p.is_symlink(), f"Unexpected symlink: {p.name}")
            if p.is_file():
                yield p.relative_to(target).as_posix(), p.stat().st_size, p.read_bytes

    @staticmethod
    def _archive(target, stack):
        archive = stack.enter_context(ZipFile(target))
        for info in archive.infolist():
            name = info.filename.rstrip("/")
            require(join("", name) == name and not stat.S_ISLNK(info.external_attr >> 16), f"Non-portable ZIP entry: {name}")
            if not info.is_dir():
                yield name, info.file_size, lambda i=info: archive.read(i)

    def __contains__(self, name):
        return name in self.files

    def need(self, name):
        if name not in self.files:
            matches = [f for f in self.files if f.split("/")[-1].casefold() == name.split("/")[-1].casefold()]
            raise ValueError(f"Missing {name}. Other locations: {matches[:4]}")
        require(self.files[name][0] > 0, f"Empty file: {name}")

    def text(self, name):
        self.need(name)
        size, read = self.files[name]
        require(size <= LIMIT, f"Metadata exceeds 16 MiB. Inspect separately: {name}")
        return read().decode("utf-8-sig")

    def load(self, name):
        try:
            obj = json.loads(self.text(name))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{name}: {exc}") from exc
        require(isinstance(obj, dict), f"Expected object in {name}")
        return obj

    def tmdl(self, model):
        root = join(model, "definition") + "/"
        return sorted(f for f in self.files if f.startswith(root) and f.endswith(".tmdl"))


def check_functions(pack, model):
    """Reject DAX functions in a model whose compatibility level cannot hold them."""
    if join(model, "model.bim") in pack:
        bim = pack.load(join(model, "model.bim"))
        count, level = len(bim.get("model", {}).get("functions", [])), bim.get("compatibilityLevel", 0)
    else:
        count = sum(len(re.findall(r"^function\s", pack.text(f), re.M)) for f in pack.tmdl(model))
        found = re.search(r"^\s*compatibilityLevel:\s*(\d+)", pack.text(join(model, "definition/database.tmdl")), re.M)
        level = int(found[1]) if found else 0
    require(not count or level >= rules.UDF_LEVEL, f"{model} defines {count} DAX functions but has compatibility level {level or 'unset'}. Functions need {rules.UDF_LEVEL} or higher")
    if count:
        print(f"Functions {model} -> {count} at compatibility level {level}")


def check_text(pack, model):
    found = []
    for f in pack.tmdl(model):
        if pack.files[f][0] > LIMIT:
            print(f"REVIEW | {f} exceeds 16 MiB, inspect its text separately")
            continue
        found += [f"{f.split('/')[-1]}:{line} {words}" for line, words in rules.tmdl_problems(pack.text(f))]
    require(not found, "; ".join(found[:8]) + (f"; and {len(found) - 8} more" if len(found) > 8 else ""))


def check_model(pack, root, dataset):
    """Returns how the report reaches its data."""
    if "byConnection" in dataset:
        return "external connection, access unverified"
    require("byPath" in dataset, f"Unsupported datasetReference in {root}")
    model = join(root, dataset["byPath"]["path"])
    pack.load(join(model, "definition.pbism"))
    if join(model, "model.bim") in pack:
        pack.need(join(model, "model.bim"))
    else:
        pack.need(join(model, "definition/database.tmdl"))
        pack.need(join(model, "definition/model.tmdl"))
    check_functions(pack, model)
    check_text(pack, model)
    return model


def check_pages(pack, root):
    """Returns the numbers of pages and visuals."""
    pages = join(root, "definition/pages")
    index = pack.load(join(pages, "pages.json"))
    order, visuals = index["pageOrder"], 0
    require(order and len(order) == len(set(order)), f"Empty or repeated page IDs in {pages}")
    require(index.get("activePageName", order[0]) in order, f"Invalid active page in {pages}")
    for pid in order:
        folder = join(pages, pid)
        require(pack.load(join(folder, "page.json"))["name"] == pid, f"Page ID mismatch in {folder}")
        for file in pack.files:
            if file.startswith(folder + "/visuals/") and file.endswith("/visual.json"):
                require(pack.load(file)["name"] == file.split("/")[-2], f"Visual ID mismatch in {file}")
                visuals += 1
    return len(order), visuals


def check_report(pack, pbir):
    root = posixpath.dirname(pbir)
    source = check_model(pack, root, pack.load(pbir)["datasetReference"])
    if join(root, "report.json") in pack:
        pack.need(join(root, "report.json"))
        print(f"Legacy report {pbir} -> {source}")
        return
    metadata = pack.load(join(root, "definition/report.json"))
    pages, visuals = check_pages(pack, root)
    for resource in metadata.get("resourcePackages", []):
        if resource.get("type") == "CustomVisual":
            folder = join(root, "CustomVisuals/" + resource["name"])
            for src in pack.load(join(folder, "package.json"))["resources"]:
                pack.need(join(folder, src["file"]))
    print(f"Report {pbir} -> {source} | {pages} pages | {visuals} visual files")


def check(target):
    """Raises ValueError with the first broken link or group of mistakes. Returns the .pbip files and the report folders."""
    with ExitStack() as stack:
        pack = Package(target, stack)
        projects = sorted(f for f in pack.files if f.endswith(".pbip"))
        reports = sorted(f for f in pack.files if f.endswith("/definition.pbir") or f == "definition.pbir")
        require(projects or reports, "No .pbip or definition.pbir entry point found")
        linked = set()
        for project in projects:
            pointers = [art["report"]["path"] for art in pack.load(project)["artifacts"] if "report" in art]
            require(pointers, f"No report pointer in {project}")
            for pointer in pointers:
                pbir = join(join(posixpath.dirname(project), pointer), "definition.pbir")
                print(f"Project {project} -> {pbir}")
                pack.need(pbir)
                linked.add(pbir)
        for pbir in reports:
            if pbir not in linked:
                print("Direct PBIR entry point only")
            check_report(pack, pbir)
        print(f"PASS | links and selected metadata only | longest relative path {max(map(len, pack.files))} chars")
        return projects, [posixpath.dirname(r) for r in reports]


ERRORS = (OSError, KeyError, ValueError, TypeError, AttributeError, BadZipFile, RuntimeError)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="Project ZIP or common root of report and model folders")
    try:
        check(parser.parse_args().package)
    except ERRORS as exc:
        sys.exit(f"FAIL | {exc}")
