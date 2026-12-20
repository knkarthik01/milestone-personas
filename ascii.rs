/// # Safety
/// The JNI caller must keep a valid, immutable byte range pinned until return.
/// No pointer escapes, blocking, allocation or JNI call inside this scan.
#[no_mangle]
pub unsafe extern "C" fn ascii_bytes(data: *const u8, len: usize) -> i32 {
    if data.is_null() || len > 65536 { return 0; }
    let bytes = unsafe { std::slice::from_raw_parts(data, len) };
    bytes.is_ascii() as i32
}

#[test]
fn edges() {
    for n in [0, 1, 127, 128, 129, 2048, 65536] {
        let mut v = vec![b'a'; n];
        assert_eq!(unsafe { ascii_bytes(v.as_ptr(), n) }, 1);
        if n > 0 {
            v[n-1] = 0x80;
            assert_eq!(unsafe { ascii_bytes(v.as_ptr(), n) }, 0);
        }
    }
    assert_eq!(unsafe { ascii_bytes(std::ptr::null(), 1) }, 0);
}
