"""Extract an archive with the system libarchive (ctypes). Names are sanitised (no absolute paths, no '..')."""
import ctypes, ctypes.util, os, sys
lib = ctypes.CDLL('libarchive.so.13')
lib.archive_read_new.restype = ctypes.c_void_p
lib.archive_read_support_filter_all.argtypes = [ctypes.c_void_p]
lib.archive_read_support_format_all.argtypes = [ctypes.c_void_p]
lib.archive_read_open_filename.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t]
lib.archive_read_next_header.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
lib.archive_entry_pathname_utf8.restype = ctypes.c_char_p
lib.archive_entry_pathname_utf8.argtypes = [ctypes.c_void_p]
lib.archive_entry_pathname.restype = ctypes.c_char_p
lib.archive_entry_pathname.argtypes = [ctypes.c_void_p]
lib.archive_entry_filetype.restype = ctypes.c_uint
lib.archive_entry_filetype.argtypes = [ctypes.c_void_p]
lib.archive_read_data.restype = ctypes.c_ssize_t
lib.archive_read_data.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
lib.archive_error_string.restype = ctypes.c_char_p
lib.archive_error_string.argtypes = [ctypes.c_void_p]
src, dst = sys.argv[1], sys.argv[2]
a = lib.archive_read_new()
lib.archive_read_support_filter_all(a); lib.archive_read_support_format_all(a)
if lib.archive_read_open_filename(a, src.encode(), 10240) != 0:
    sys.exit('open failed: %s' % lib.archive_error_string(a))
e = ctypes.c_void_p(); n = 0
buf = ctypes.create_string_buffer(65536)
while True:
    r = lib.archive_read_next_header(a, ctypes.byref(e))
    if r == 1: break
    if r < -20: sys.exit('header error: %s' % lib.archive_error_string(a))
    raw = lib.archive_entry_pathname_utf8(e) or lib.archive_entry_pathname(e)
    name = raw.decode('utf-8', 'replace').replace('\\', '/')
    parts = [p for p in name.split('/') if p not in ('', '.', '..')]
    if not parts: continue
    out = os.path.join(dst, *parts)
    if lib.archive_entry_filetype(e) == 0o040000:
        os.makedirs(out, exist_ok=True); continue
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'wb') as f:
        while True:
            k = lib.archive_read_data(a, buf, len(buf))
            if k < 0: sys.exit('data error in %s: %s' % (name, lib.archive_error_string(a)))
            if k == 0: break
            f.write(buf.raw[:k])
    n += 1
print('extracted', n, 'files')
