#include <jni.h>
#include <stdint.h>
#include <stddef.h>

extern int32_t ascii_bytes(const uint8_t *data, size_t len);

JNIEXPORT jboolean JNICALL
Java_org_apache_spark_unsafe_types_AsciiGate_ascii(
        JNIEnv *env, jclass cls, jbyteArray bytes, jint start, jint size) {
    (void) cls;
    if (!bytes || start < 0 || size < 0 || size > 65536) return JNI_FALSE;
    jsize total = (*env)->GetArrayLength(env, bytes);
    if (start > total - size) return JNI_FALSE;
    void *p = (*env)->GetPrimitiveArrayCritical(env, bytes, NULL);
    if (!p) return JNI_FALSE;
    int32_t ok = ascii_bytes((const uint8_t *)p + start, (size_t)size);
    (*env)->ReleasePrimitiveArrayCritical(env, bytes, p, JNI_ABORT);
    return ok ? JNI_TRUE : JNI_FALSE;
}
