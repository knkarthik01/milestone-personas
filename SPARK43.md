# Does a Rust fast path help Spark SQL length?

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
