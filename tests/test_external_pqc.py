import ctypes, json, subprocess, time, urllib.request, os

# 1. Test in-process connection to vss_pqc.dll via Python ctypes
dll = ctypes.CDLL(os.path.abspath('scratch/vss_pqc.dll'))
pk = ctypes.create_string_buffer(1184)
sk = ctypes.create_string_buffer(2400)
ct = ctypes.create_string_buffer(1088)
ss1 = ctypes.create_string_buffer(32)
ss2 = ctypes.create_string_buffer(32)
assert dll.vss_mlkem768_keygen(pk, sk) == 1
assert dll.vss_mlkem768_encaps(ct, ss1, pk) == 1
assert dll.vss_mlkem768_decaps(ss2, ct, sk) == 1
assert ss1.raw == ss2.raw
print("PASS: External Python ctypes <-> vss_pqc.dll (ML-KEM-768)")

# 2. Test localhost HTTP/JSON connection to pqc_service.vss
exe = os.path.abspath('scratch/vss_gcc.exe')
proc = subprocess.Popen([exe, 'run', 'examples/flagship/vss_pqc_bridge/pqc_service.vss', '7'],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
time.sleep(0.5)

base = 'http://127.0.0.1:18443'
def post(path, obj):
    req = urllib.request.Request(f'{base}{path}', data=json.dumps(obj).encode(), method='POST')
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read().decode())

with urllib.request.urlopen(f'{base}/health', timeout=5) as r:
    h = json.loads(r.read().decode())
    assert h['status'] == 'ok'

kp = post('/kem/keygen', {})
enc = post('/kem/encaps', {'public_key': kp['public_key']})
dec = post('/kem/decaps', {'ciphertext': enc['ciphertext'], 'secret_key': kp['secret_key']})
assert enc['shared_secret'] == dec['shared_secret']

skp = post('/sign/keygen', {})
sig = post('/sign', {'message': 'external-app-payload', 'secret_key': skp['secret_key']})
ver = post('/verify', {'message': 'external-app-payload', 'signature': sig['signature'], 'public_key': skp['public_key']})
assert ver['valid'] is True

out, err = proc.communicate(timeout=10)
assert proc.returncode == 0, err
print("PASS: External Python HTTP/JSON <-> pqc_service.vss (ML-KEM-768 + PQ-Sig)")
