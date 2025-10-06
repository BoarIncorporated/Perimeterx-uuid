from secrets import token_bytes
from time import time
from datetime import datetime
from random import random


def xr(t, e=0):
    r = [f"{i:02x}" for i in range(256)]
    return (
        r[t[e]]  + r[t[e+1]] + r[t[e+2]]  + r[t[e+3]] + "-" +
        r[t[e+4]]  + r[t[e+5]] + "-" +
        r[t[e+6]]  + r[t[e+7]] + "-" +
        r[t[e+8]]  + r[t[e+9]] + "-" +
        r[t[e+10]] + r[t[e+11]] + r[t[e+12]] + r[t[e+13]] + r[t[e+14]] + r[t[e+15]]
    )


def get_id(t=None, e=None, n=None, r_flag=False):
    mr = 0
    gr = bytearray(token_bytes(16))
    Tr = int(time() * 1000) - 432
    dr = [ (1 | gr[0]), gr[1], gr[2], gr[3], gr[4], gr[5] ]
    alt_uuid = ""
    if r_flag:
        try:
            rand_str = str(datetime.now().timestamp() * random())
            seq = [int(ch) if ch.isdigit() else 0 for ch in rand_str.replace('.', str(ord('.')), 1)[-16:]]
            alt_uuid = xr(seq, 0)
        except Exception:
            pass

    c = (e and n) or 0
    f = list(e) if e else []

    u = t.get('clockseq', 10648) if t else 10648

    msecs = t.get('msecs', int(time() * 1000)) if t else int(time() * 1000)

    nsecs = t.get('nsecs', mr + 1) if t else mr + 1

    delta = (msecs - Tr) + (nsecs - mr) / 1e4
    if delta < 0 and (not t or 'clockseq' not in t):
        u = (u + 1) & 0x3fff
    if (delta < 0 or msecs > Tr) and (not t or 'nsecs' not in t):
        nsecs = 0
    if nsecs >= 1e4:
        raise Exception("uuid.v1(): Can't create more than 10M uuids/sec")
    Tr = msecs
    mr = nsecs
    uuid_ts = msecs + 12219292800000

    ts_low = uuid_ts & 0x0fffffff
    v = (10000 * ts_low + nsecs) % 0x100000000
    f.extend([ (v >> 24) & 0xff, (v >> 16) & 0xff, (v >> 8) & 0xff, v & 0xff ])
    g = (int(uuid_ts / 0x100000000 * 10000)) & 0x0fffffff
    f.extend([ (g >> 8) & 0xff, g & 0xff, ((g >> 24) & 0x0f) | 0x10, (g >> 16) & 0xff ])
    f.extend([ (u >> 8) | 0x80, u & 0xff ])
    f.extend(dr)

    uuid_str = xr(f)
    return alt_uuid if alt_uuid == uuid_str else uuid_str