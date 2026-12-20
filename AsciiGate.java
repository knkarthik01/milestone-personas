package org.apache.spark.unsafe.types;

import java.lang.invoke.MethodHandles;
import java.lang.invoke.VarHandle;
import java.nio.ByteOrder;

public final class AsciiGate {
    private static final boolean RUST = "rust".equals(System.getProperty("trial.mode"));
    private static final VarHandle LONG = MethodHandles.byteArrayViewVarHandle(
        long[].class, ByteOrder.nativeOrder());
    private static volatile boolean observed;
    static {
        if (RUST) System.load(System.getProperty("trial.lib"));
    }

    private static native boolean ascii(byte[] b, int start, int n);

    static boolean accept(byte[] b, int start, int n) {
        boolean ok = RUST ? ascii(b, start, n) : javaAscii(b, start, n);
        if (ok && !observed) observed = true;
        return ok;
    }

    public static void reset() { observed = false; }
    public static boolean observed() { return observed; }

    private static boolean javaAscii(byte[] data, int offset, int size) {
        int end = offset + size;
        while (offset <= end - 8) {
            if (((long) LONG.get(data, offset) & 0x8080808080808080L) != 0) return false;
            offset += 8;
        }
        while (offset < end) if (data[offset++] < 0) return false;
        return true;
    }
}
