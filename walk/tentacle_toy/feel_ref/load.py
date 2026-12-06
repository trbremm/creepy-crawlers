import zipfile, pickle, numpy as np, json, sys, io
def load_pt(path):
    z = zipfile.ZipFile(path); names = z.namelist(); pk = [n for n in names if n.endswith('data.pkl')][0]; root = pk[:-len('data.pkl')]
    class St:
        def __init__(s, dt): s.dt = dt
    DT = {'FloatStorage': np.float32, 'DoubleStorage': np.float64, 'LongStorage': np.int64, 'IntStorage': np.int32}
    def rebuild(storage, offset, size, stride, *a): arr = storage; n = int(np.prod(size)) if size else 1; return arr[offset:offset + n].reshape(size).copy()
    class U(pickle.Unpickler):
        def find_class(s, mod, name):
            if mod == 'torch._utils' and name == '_rebuild_tensor_v2': return rebuild
            if mod == 'torch' and name in DT: return St(DT[name])
            if mod == 'collections' and name == 'OrderedDict': import collections; return collections.OrderedDict
            raise pickle.UnpicklingError(f'refused {mod}.{name}')
        def persistent_load(s, pid): _, st, key, loc, n = pid; return np.frombuffer(z.read(root + 'data/' + key), dtype=st.dt)
    return U(io.BytesIO(z.read(pk))).load()
if __name__ == '__main__':
    d = load_pt(sys.argv[1]); print({k: (v if not hasattr(v, 'items') else {a: b.shape for a, b in v.items()}) for k, v in d.items()})
