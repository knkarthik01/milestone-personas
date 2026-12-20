"""Inventory all Spark 4.3.0 sources, build an isolated class overlay and run local SQL."""
import argparse
import collections
import csv
import difflib
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import statistics
import subprocess as sp
import urllib.request
import zipfile

REV = "98bc0212c94705434471627068f41e374ccab143"
TARGET = "common/unsafe/src/main/java/org/apache/spark/unsafe/types/UTF8String.java"
OUT = Path("spark-results")
BUILD = Path("spark-build")
MODES = ["stock", "java", "rust"]
CASES = ["long_ascii", "short_ascii", "unicode", "late_unicode"]
INSERT = """    // Experimental fast path. Java retains all non-ASCII and off-heap handling.
    if (numBytes >= 128 && numBytes <= 65536 && base instanceof byte[] data) {
      long index = offset - BYTE_ARRAY_OFFSET;
      if (index >= 0 && index <= data.length - numBytes
          && AsciiGate.accept(data, (int) index, numBytes)) {
        return numBytes;
      }
    }
"""


def scan(archive):
    OUT.mkdir(exist_ok=True)
    BUILD.mkdir(exist_ok=True)
    counts = collections.Counter()
    groups = collections.Counter()
    paths = []
    calls = []
    with zipfile.ZipFile(archive) as z:
        if z.comment.decode() != REV:
            raise ValueError("Expected GitHub Spark 4.3.0 ZIP at " + REV)
        root = z.namelist()[0].split("/")[0] + "/"
        for f in z.infolist():
            if f.is_dir():
                continue
            name = f.filename.removeprefix(root)
            ext = Path(name).suffix
            counts[ext] += 1
            if ext not in (".scala", ".java", ".rs"):
                continue
            area = "main" if "/src/main/" in name else "test" if "/src/test/" in name else "other"
            groups[(name.split("/")[0], area, ext)] += 1
            code = z.read(f)
            if ext == ".java":
                paths.append((name, area, code.count(b"\n")))
            if b".numChars" in code:
                calls.append(name)
        source = z.read(root + TARGET)
        blob = hashlib.sha1(b"blob %d\0" % len(source) + source).hexdigest()
        if blob != "99b641a2a9a7fd2e81dcfba0330124540efedaf6":
            raise ValueError("Unexpected UTF8String source")
        launcher = z.read(root + "launcher/src/main/java/org/apache/spark/launcher/JavaModuleOptions.java")
    for file, header, rows in [
        ("inventory.csv", ["module", "area", "language", "files"], [(*k,v) for k,v in sorted(groups.items())]),
        ("java-files.csv", ["path", "area", "newlines"], sorted(paths))]:
        with (OUT/file).open("w", newline="", encoding="utf8") as out:
            writer = csv.writer(out)
            writer.writerow(header)
            writer.writerows(rows)
    (OUT/"numChars-references.txt").write_text("\n".join(sorted(calls))+"\n")
    info = dict(commit=REV, files=sum(counts.values()), java=counts[".java"], scala=counts[".scala"],
                rust=counts[".rs"], java_main=sum(a=="main" for _,a,_ in paths))
    print(info, flush=True)
    (OUT/"scope.json").write_text(json.dumps(info, indent=2))
    original = source.decode()
    marker = "  private int getNumChars() {\n"
    if original.count(marker) != 1:
        raise ValueError("Patch context changed")
    modified = original.replace(marker, marker + INSERT)
    (BUILD/"UTF8String.java").write_text(modified, encoding="utf8")
    patch = difflib.unified_diff(original.splitlines(True), modified.splitlines(True), "a/"+TARGET, "b/"+TARGET)
    (OUT/"spark43.patch").write_bytes("".join(patch).encode("utf8"))
    return re.findall(r'"(-[^"]+)"', launcher.decode().split("DEFAULT_MODULE_OPTIONS = {")[1].split("};")[0])


def execute(*args):
    print(">", *args, flush=True)
    sp.run(args, check=True)


def build():
    import pyspark
    if pyspark.__version__ != "4.3.0":
        raise ValueError("Use pyspark==4.3.0")
    jars = str(Path(pyspark.__file__).parent/"jars"/"*")
    jdk = Path(shutil.which("javac")).resolve().parent.parent
    execute("rustc", "--test", "ascii.rs", "-o", BUILD/"rust-tests")
    execute(BUILD/"rust-tests")
    execute("rustc", "--crate-type=staticlib", "-C", "opt-level=3", "-C", "panic=abort",
            "-C", "relocation-model=pic", "ascii.rs", "-o", BUILD/"libascii.a")
    execute("gcc", "-O3", "-shared", "-fPIC", "-I"+str(jdk/"include"),
            "-I"+str(jdk/"include/linux"), "bridge.c", BUILD/"libascii.a",
            "-ldl", "-lpthread", "-lm", "-o", BUILD/"libreview.so")
    execute("javac", "-proc:none", "-encoding", "UTF-8", "-cp", jars, "-d", BUILD/"app", "SparkTrial.java")
    execute("javac", "-proc:none", "-encoding", "UTF-8", "-cp", jars, "-d", BUILD/"overlay",
            BUILD/"UTF8String.java", "AsciiGate.java")
    return jars


def report(rows, smoke):
    lines = ["# Spark SQL length on Spark 4.3.0", "",
             "Smoke test only. No performance conclusions." if smoke else
             "Local two-thread SQL. Median of fork medians in milliseconds. Ratios above one favor Rust.",
             "", "| Input | Stock | Java fast path | Rust JNI | Stock / Rust | Java / Rust |",
             "|---|---:|---:|---:|---:|---:|"]
    for case in CASES:
        med = []
        for mode in MODES:
            forks = collections.defaultdict(list)
            for m, fork, c, trial, elapsed, result in rows:
                if c == case and m == mode:
                    forks[fork].append(elapsed)
            if len(forks) != (1 if smoke else 3) or any(len(v) != (2 if smoke else 7) for v in forks.values()):
                raise ValueError("Incomplete measurements")
            med.append(statistics.median(statistics.median(v) for v in forks.values()))
        s,j,r = med
        lines.append(f"| {case} | {s:.2f} | {j:.2f} | {r:.2f} | {s/r:.3f}x | {j/r:.3f}x |")
    lines += ["", "All measured outputs matched. These results apply only to the tested queries.",
              "Inspect raw.csv, per-fork logs and query plans before deciding. No automatic approval."]
    content = "\n".join(lines)+"\n"
    print(content)
    (OUT/"report.md").write_text(content)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as summary:
            summary.write(content)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--inventory-only", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    a = parser.parse_args()
    BUILD.mkdir(exist_ok=True)
    archive = a.archive or BUILD/"source.zip"
    if not a.archive and not archive.exists():
        urllib.request.urlretrieve("https://codeload.github.com/apache/spark/zip/"+REV, archive)
    OUT.mkdir(exist_ok=True)
    (OUT/"report.md").unlink(missing_ok=True)
    opts = scan(archive)
    if a.inventory_only:
        return
    jars = build()
    (OUT/"runtime.txt").write_text(platform.platform()+"\n" + "\n".join(
        sp.check_output(cmd, stderr=sp.STDOUT, text=True) for cmd in
        [["java","-version"],["rustc","--version"],["gcc","--version"],["lscpu"]]))
    rows = []
    answers = {}
    reference = None
    for fork in range(1 if a.smoke else 3):
        for mode in MODES[fork:]+MODES[:fork]:
            cp = [str(BUILD/"app"), jars]
            if mode != "stock":
                cp.insert(0,str(BUILD/"overlay"))
            log = OUT/f"{fork}-{mode}.log"
            cmd = ["java", "-Xmx3g", "-XX:ActiveProcessorCount=2", *opts,
                   "-Dtrial.mode="+mode, "-Dtrial.lib="+str((BUILD/"libreview.so").resolve()),
                   "-cp",os.pathsep.join(cp),"SparkTrial","smoke" if a.smoke else "full"]
            print("Running", log, flush=True)
            with log.open("w") as file:
                ret = sp.run(cmd, stdout=file, stderr=sp.STDOUT, env=dict(os.environ, SPARK_LOCAL_IP="127.0.0.1"))
            output = log.read_text(errors="replace")
            if ret.returncode:
                print(output[-4000:])
                ret.check_returncode()
            parity = re.search(r"^PARITY (\w+)$", output, re.M)
            if not parity:
                raise ValueError("Missing parity result")
            reference = reference or parity[1]
            if reference != parity[1]:
                raise ValueError("Byte-level parity failure")
            for line in output.splitlines():
                if line.startswith("TIME "):
                    _, case, trial, ms, answer = line.split()
                    if answers.setdefault(case,answer) != answer:
                        raise ValueError("SQL result mismatch")
                    rows.append((mode,fork,case,int(trial),float(ms),answer))
            with (OUT/"raw.csv").open("w",newline="") as f:
                w = csv.writer(f)
                w.writerow(["mode","fork","case","trial","ms","sum"])
                w.writerows(rows)
    report(rows,a.smoke)


if __name__ == "__main__":
    main()
