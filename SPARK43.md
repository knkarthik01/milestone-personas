# Does a Rust fast path help Spark SQL length?

[Narrated demo](https://github.com/knkarthik01/milestone-personas/raw/refs/heads/main/spark43-review.mp4) · [Captions](spark43-review.srt) · [Successful Actions run](https://github.com/knkarthik01/milestone-personas/actions/runs/50670675426) · [Raw timings](spark43-raw.csv) · [Java patch](spark43.patch) · [Rust implementation](ascii.rs)

## What we measured on December 20, 2026

The Rust build took **84.30 ms** on the long ASCII workload. Stock Spark took 537.87 ms and the Java fast path took 91.65 ms. The Rust version cut median time by 8.0% versus optimized Java, with overlapping ranges across three rounds. Its advantage over stock on this query does not establish that Rust is generally faster than Java.

![Median query time by workload for stock Spark, optimized Java and Rust JNI](spark43-runtime.svg)

| Cached string workload | Stock (ms) | Java fast path (ms) | Rust JNI (ms) | Rust time versus stock |
|---|---:|---:|---:|---:|
| 2,048 ASCII characters plus ID | 537.87 | 91.65 | 84.30 | 84.3% shorter |
| 24 ASCII characters plus ID | 62.68 | 70.41 | 73.60 | 17.4% longer |
| Repeated Japanese text and emoji plus ID | 135.15 | 147.61 | 152.49 | 12.8% longer |
| 2,047 ASCII characters, é and ID | 507.73 | 489.80 | 484.35 | 4.6% shorter |

The short case bypasses the fast path. Its variation cannot be attributed to JNI calls on those strings. Inputs are synthetic and the timings are real. The query was SELECT sum(length(s)) FROM strings over 120,000 cached rows, including nulls. One GitHub-hosted Linux runner used Spark local[2], Temurin 17 and Rust 1.100.1. All 252 measured totals matched, and all nine JVMs produced the same digest over 12,000 byte slices each.

### Variation across JVMs

![Three JVM medians per implementation and workload, with separate time scales](spark43-forks.svg)

For long ASCII, the Java fast path ranged from 82.54 to 99.90 ms and Rust JNI ranged from 82.73 to 88.72 ms. The ranges overlap. Three JVMs on a single host leave uncertainty about how consistently Rust would win. The dots are offset vertically to separate nearby measurements.

## Retrospective milestone review

| AI persona | Scope | Correctness for the experiment | Prefer Rust for wider use |
|---|---:|---:|---:|
| Spark maintainer | 9 | 8 | 5 |
| Runtime engineer | 9 | 8 | 5 |
| Performance engineer | 10 | 8 | 4 |

**Hold wider adoption.** The reviewers assessed supplied evidence after the run. These are AI judgments out of ten, not Apache endorsements or live approvals. Repeat across hosts with realistic string lengths, per-case counters and GC profiling. Keep the Java baseline. Run `python spark43_reviews.py` to validate quotes and replay [the recorded reviews](spark43-reviews.json) offline. The replay always refers to run 50670675426. A fresh run needs fresh reviews.

Independent experiment on [Apache Spark v4.3.0](https://github.com/apache/spark/tree/98bc0212c94705434471627068f41e374ccab143). No changes to Apache's repository. This experiment replaces one method's hot path through a classpath overlay. Most of Spark remains JVM code.

## Run

On Linux x86-64 use Python 3.12, OpenJDK 17 including javac and headers, GCC, rustc, and at least 5 GB free RAM. In the project root run the following commands. The first run downloads PySpark and a pinned GitHub ZIP. It requires no API keys.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pyspark==4.3.0
python -m unittest -v test_spark43
python spark43.py --smoke
python spark43.py
~~~

On GitHub use Actions → Spark 4.3 Java and Rust → Run workflow. The summary and spark43-results artifact contain the measurements. On Windows use Linux through WSL2 or the hosted workflow. For a Python-only inventory run python spark43.py --inventory-only with optional --archive pointing to the GitHub v4.3.0 ZIP. Keep smoke and full runs in separate folders if you need both sets of logs. Unit tests for reporting use fabricated timing inputs. Only a completed full run supplies measurements.

## What changed

The archive has 27,196 non-directory entries. Of 1,348 Java and 6,339 Scala files, 997 Java files are under src/main, including examples. The inventory lists all Java paths, grouped counts and text references to .numChars. Counts cannot identify CPU hotspots.

[Spark SQL Length](https://github.com/apache/spark/blob/v4.3.0/sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/stringExpressions.scala) calls [UTF8String.numChars](https://github.com/apache/spark/blob/v4.3.0/common/unsafe/src/main/java/org/apache/spark/unsafe/types/UTF8String.java) for strings. The original counts code points by stepping through UTF-8 lead bytes. ASCII has one byte per code point. For on-heap slices of 128 through 65,536 bytes, check for ASCII first. Return byte length on success. Otherwise execute Spark's original loop, including for malformed data. The cache and binary-length path stay unchanged.

| Variant | Implementation |
|---|---|
| stock | PySpark 4.3.0 distribution jars, no overlay |
| java | Same tagged source plus an eight-byte Java high-bit check |
| rust | Same overlay with a JNI array critical section and Rust slice is_ascii |

Inspect spark-results/spark43.patch, AsciiGate.java, bridge.c and ascii.rs. The patch is an excerpt of an Apache-2.0 source change. The script compiles it with its helper, leaving the installed jars untouched. Remove the classpath overlay to roll back. A missing native library fails the Rust trial to avoid timing a silent fallback.

## How to judge the result

1. **Spark maintainer.** Match checksums of 12,000 deterministic byte slices across modes, including offsets, malformed bytes and cached repeat calls. Check every SQL sum against an independent formula. A mismatch stops the run.
2. **Runtime engineer.** Inspect CLASS and physical plans in the logs. Each long-ASCII query must observe a fast-path acceptance in patched modes. This flag is process-wide and cannot count rows or prove complete coverage. Array pinning or copying, JNI transitions and a second scan on late Unicode can outweigh faster ASCII handling.
3. **Performance engineer.** Compare all four workloads. Three fresh JVMs per mode rotate execution order. Each JVM runs four warmups and seven timed executions per workload. The reported number is the median of three fork medians. Times cover SQL planning through result collection on cached data, excluding startup, input materialization and compilation. Query results include null handling. Review raw variation before interpreting small differences.
4. **Human owner.** Keep the result exploratory. If Rust beats stock but loses to optimized Java, prefer the Java change for further study. If both win, repeat on representative production data and measure GC, CPU and memory before rollout. Never extrapolate this local two-thread result to joins, shuffle, storage, streaming or an entire cluster.

The framework's reviewer plan is spark43-plan.json. Review real artifacts at each milestone with a provider of your choice. No AI score or owner approval is implied by the automated checks. Run upstream UTF8String tests, off-heap and concurrency stress tests before proposing an upstream patch. No production deployment is included.
