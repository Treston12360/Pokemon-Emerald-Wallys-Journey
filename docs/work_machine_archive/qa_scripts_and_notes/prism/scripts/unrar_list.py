# List or extract an archive with libarchive (ctypes). Paths sanitised: no absolute, no '..'.
import ctypes, sys, os
la = ctypes.CDLL('/usr/lib/x86_64-linux-gnu/libarchive.so.13')
la.archive_read_new.restype = ctypes.c_void_p
la.archive_entry_pathname.restype = ctypes.c_char_p
la.archive_entry_pathname.argtypes = [ctypes.c_void_p]
la.archive_entry_size.restype = ctypes.c_int64
la.archive_entry_size.argtypes = [ctypes.c_void_p]
la.archive_entry_filetype.restype = ctypes.c_uint
la.archive_entry_filetype.argtypes = [ctypes.c_void_p]
for f in ('archive_read_support_format_all','archive_read_support_filter_all','archive_read_free','archive_read_data_skip'):
    getattr(la,f).argtypes=[ctypes.c_void_p]
la.archive_read_open_filename.argtypes=[ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t]
la.archive_read_next_header.argtypes=[ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
la.archive_read_data.argtypes=[ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
la.archive_read_data.restype=ctypes.c_ssize_t
la.archive_error_string.restype=ctypes.c_char_p
la.archive_error_string.argtypes=[ctypes.c_void_p]
src, out = sys.argv[1], (sys.argv[2] if len(sys.argv)>2 else None)
a = la.archive_read_new(); la.archive_read_support_format_all(a); la.archive_read_support_filter_all(a)
if la.archive_read_open_filename(a, src.encode(), 1<<16) != 0: sys.exit('open: %s' % la.archive_error_string(a))
e = ctypes.c_void_p(); n=0; tot=0
buf = ctypes.create_string_buffer(1<<20)
while True:
    r = la.archive_read_next_header(a, ctypes.byref(e))
    if r == 1: break
    if r < -20: sys.exit('header: %s' % la.archive_error_string(a))
    name = la.archive_entry_pathname(e).decode('utf-8','replace').replace('\\','/')
    size = la.archive_entry_size(e); ft = la.archive_entry_filetype(e)
    parts=[p for p in name.split('/') if p not in ('','.','..')]
    isreg = ft == 0o100000
    if out is None:
        if isreg: print(size, '/'.join(parts)); n+=1; tot+=size
        la.archive_read_data_skip(a); continue
    if not isreg: la.archive_read_data_skip(a); continue
    dst=os.path.join(out,*parts); os.makedirs(os.path.dirname(dst),exist_ok=True)
    with open(dst,'wb') as fo:
        while True:
            k=la.archive_read_data(a, buf, len(buf))
            if k<0: sys.exit('data: %s' % la.archive_error_string(a))
            if k==0: break
            fo.write(buf.raw[:k])
    n+=1; tot+=size
la.archive_read_free(a)
print('files', n, 'bytes', tot, file=sys.stderr)
