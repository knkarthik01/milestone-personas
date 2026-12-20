import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import org.apache.spark.sql.*;
import org.apache.spark.unsafe.types.UTF8String;

public final class SparkTrial {
    static final String MODE = System.getProperty("trial.mode");

    static void parity() throws Exception {
        Random rnd = new Random(430);
        MessageDigest dig = MessageDigest.getInstance("SHA-256");
        for (int i = 0; i < 12000; i++) {
            int n = i < 260 ? i : rnd.nextInt(4097);
            byte[] b = new byte[n+17];
            if (i%4 == 0) rnd.nextBytes(b);
            else {
                Arrays.fill(b, (byte) 'x');
                if (n > 0 && i%4 == 1) b[6+n] = (byte) 0xff;
                if (n > 0 && i%4 == 2) b[7+rnd.nextInt(n)] = (byte) 0xe2;
            }
            UTF8String s = UTF8String.fromBytes(b,7,n);
            int count = s.numChars();
            if (s.numChars() != count || (i%4==3 && count!=n)) throw new AssertionError();
            dig.update((count + "\n").getBytes(StandardCharsets.UTF_8));
        }
        System.out.println("PARITY " + HexFormat.of().formatHex(dig.digest()));
    }

    static void run(SparkSession spark, String name, String payload, int width, int n,
                    int warmups, int reps) throws Exception {
        Dataset<Row> input = spark.range(0,n,1,4)
            .selectExpr("if(id % 31 = 0, cast(null as string), concat(" + payload +
                        ", cast(id as string))) as s").cache();
        long expected = 0;
        for (int i=0;i<n;i++) if (i%31 != 0) expected += width+Integer.toString(i).length();
        if (input.count()!=n) throw new AssertionError();
        input.createOrReplaceTempView("strings");
        String sql = "SELECT sum(length(s)) AS total FROM strings";
        System.out.println("CASE " + name + " " + sql);
        spark.sql(sql).explain(true);
        Class<?> gate = MODE.equals("stock") ? null :
            Class.forName("org.apache.spark.unsafe.types.AsciiGate");
        for (int i=-warmups;i<reps;i++) {
            if (gate!=null && name.equals("long_ascii")) gate.getMethod("reset").invoke(null);
            long start = System.nanoTime();
            long actual = spark.sql(sql).collectAsList().get(0).getLong(0);
            long elapsed = System.nanoTime()-start;
            if (actual != expected) throw new AssertionError(name + " " + actual + " != " + expected);
            if (gate!=null && name.equals("long_ascii") &&
                !Boolean.TRUE.equals(gate.getMethod("observed").invoke(null)))
                throw new AssertionError("Fast path never accepted an ASCII string");
            if (i>=0) System.out.printf(Locale.ROOT,"TIME %s %d %.6f %d%n",name,i,elapsed/1e6,actual);
        }
        input.unpersist(true);
    }

    public static void main(String[] args) throws Exception {
        boolean smoke = args[0].equals("smoke");
        int n = smoke ? 5000 : 120000, w = smoke ? 1 : 4, r = smoke ? 2 : 7;
        String source = UTF8String.class.getProtectionDomain().getCodeSource().getLocation().toString();
        System.out.println("CLASS " + source);
        if (source.contains("/overlay/") == MODE.equals("stock")) throw new AssertionError(source);
        parity();
        SparkSession spark = SparkSession.builder().master("local[2]").appName("Spark43-" + MODE)
            .config("spark.ui.enabled","false").config("spark.sql.adaptive.enabled","false")
            .config("spark.sql.inMemoryColumnarStorage.compressed","false")
            .config("spark.sql.shuffle.partitions","2").getOrCreate();
        try {
            if (!spark.version().equals("4.3.0")) throw new AssertionError(spark.version());
            spark.sparkContext().setLogLevel("ERROR");
            run(spark,"long_ascii","repeat('a',2048)",2048,n,w,r);
            run(spark,"short_ascii","repeat('b',24)",24,n,w,r);
            run(spark,"unicode","repeat('東京😀',120)",360,n,w,r);
            run(spark,"late_unicode","concat(repeat('a',2047),'é')",2048,n,w,r);
        } finally { spark.stop(); }
    }
}
