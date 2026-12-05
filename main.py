import os, json
from http.client import HTTPConnection
from urllib.parse import urlparse

def _fr(s):
    return 2 * (s & 3) + ((s >> 2) & 1), s >> 2

def _ix(f, r):
    if 0 <= f < 8 and 0 <= r < 8:
        return r * 4 + (f - (r & 1)) // 2
    return -1

UP, DN, JUP, JDN = [], [], [], []
for s in range(32):
    f, r = _fr(s)
    up, dn, jup, jdn = [], [], [], []
    for df in (-1, 1):
        t = _ix(f + df, r + 1)
        if t >= 0: up.append(t)
        t = _ix(f + df, r - 1)
        if t >= 0: dn.append(t)
        m = _ix(f + df, r + 1); l = _ix(f + 2 * df, r + 2)
        if m >= 0 and l >= 0: jup.append((m, l))
        m = _ix(f + df, r - 1); l = _ix(f + 2 * df, r - 2)
        if m >= 0 and l >= 0: jdn.append((m, l))
    UP.append(up); DN.append(dn); JUP.append(jup); JDN.append(jdn)
ALL = [UP[s] + DN[s] for s in range(32)]
JALL = [JUP[s] + JDN[s] for s in range(32)]
UPM = [sum(1 << t for t in UP[s]) for s in range(32)]
DNM = [sum(1 << t for t in DN[s]) for s in range(32)]
ALM = [UPM[s] | DNM[s] for s in range(32)]
MID = {}
for s in range(32):
    for m, l in JALL[s]:
        MID[(s, l)] = m
FLIP = [(7 - (s >> 2)) * 4 + (3 - (s & 3)) for s in range(32)]
FB = [[sum(((b >> i) & 1) << FLIP[t * 8 + i] for i in range(8)) for b in range(256)] for t in range(4)]

def flip(b):
    return FB[0][b & 255] | FB[1][b >> 8 & 255] | FB[2][b >> 16 & 255] | FB[3][b >> 24 & 255]

NAME = [chr(97 + 2 * (s & 3) + ((s >> 2) & 1)) + str((s >> 2) + 1) for s in range(32)]

MPST = [4,10,8,10, 2,5,5,0, 1,6,8,4, 4,10,10,2,
        4,11,12,6, 9,14,14,8, 18,22,22,18, 0,0,0,0]
KPST = [-2,-6,-6,-12, 2,4,2,-10, -6,10,12,4, 4,15,14,-6,
        -6,14,15,4, 4,12,10,-6, -10,2,4,2, -12,-6,-6,-2]
MP = [100 + v for v in MPST]
KP = [148 + v for v in KPST]
MPF = [MP[FLIP[s]] for s in range(32)]
KPF = [KP[FLIP[s]] for s in range(32)]
EDGE = (1 << 0) | (1 << 7) | (1 << 8) | (1 << 15) | (1 << 16) | (1 << 23) | (1 << 24) | (1 << 31)
CENT = (1 << 9) | (1 << 10) | (1 << 13) | (1 << 14) | (1 << 17) | (1 << 18) | (1 << 21) | (1 << 22)

def _bits(b):
    while b:
        l = b & -b
        yield l.bit_length() - 1
        b ^= l

def _jd(s, king, occ, em, ek, path, cm, ck, out):
    for mid, land in (JALL[s] if king else JUP[s]):
        if occ >> land & 1: continue
        if em >> mid & 1:
            nem, nek, ncm, nck = em ^ (1 << mid), ek, cm + 1, ck
        elif ek >> mid & 1:
            nem, nek, ncm, nck = em, ek ^ (1 << mid), cm, ck + 1
        else:
            continue
        nocc = occ ^ (1 << s) ^ (1 << mid) | (1 << land)
        if not king and land >= 28:
            out.append((path + (land,), ncm, nck, True))
        else:
            n0 = len(out)
            _jd(land, king, nocc, nem, nek, path + (land,), ncm, nck, out)
            if len(out) == n0:
                out.append((path + (land,), ncm, nck, False))

def gen_caps(M, K, E, EK):
    occ = M | K | E | EK
    out = []
    for s in _bits(M):
        _jd(s, False, occ, E, EK, (s,), 0, 0, out)
    for s in _bits(K):
        _jd(s, True, occ, E, EK, (s,), 0, 0, out)
    return out

def gen_quiet(M, K, E, EK):
    occ = M | K | E | EK
    out = []
    for s in _bits(M):
        for t in UP[s]:
            if not occ >> t & 1:
                out.append(((s, t), t >= 28))
    for s in _bits(K):
        for t in ALL[s]:
            if not occ >> t & 1:
                out.append(((s, t), False))
    return out

def make(M, K, E, EK, path):
    s, e = path[0], path[-1]
    man = (M >> s) & 1
    if man: M ^= 1 << s
    else: K ^= 1 << s
    if abs((s >> 2) - (path[1] >> 2)) == 2:
        for a, b in zip(path, path[1:]):
            m = MID[(a, b)]
            if (E >> m) & 1: E ^= 1 << m
            else: EK ^= 1 << m
    if man and e < 28: M |= 1 << e
    else: K |= 1 << e
    return flip(E), flip(EK), flip(M), flip(K)

def _vt(tab):
    return [[sum(tab[t * 8 + i] for i in range(8) if b >> i & 1) for b in range(256)] for t in range(4)]
VMP, VKP, VMF, VKF = _vt(MP), _vt(KP), _vt(MPF), _vt(KPF)
def _vs(V, b):
    return V[0][b & 255] + V[1][b >> 8 & 255] + V[2][b >> 16 & 255] + V[3][b >> 24 & 255]

def ev(M, K, E, EK, nc, al, be):
    base = _vs(VMP, M) + _vs(VKP, K) - _vs(VMF, E) - _vs(VKF, EK)
    if nc < 20 and (base + 120 <= al or base - 120 >= be):
        return base
    pm, pk, em, ek = M.bit_count(), K.bit_count(), E.bit_count(), EK.bit_count()
    mt = 100 * (pm - em) + 148 * (pk - ek)
    np_ = pm + pk + em + ek
    sc = base
    if mt:
        sc += mt * (24 - np_) // 48
        if np_ <= 10:
            sc += mt * (12 - np_) // 24
    if pk and not ek: sc += 16
    elif ek and not pk: sc -= 16
    if em:
        if M & 10 == 10: sc += 12
        if M & 38 == 38: sc += 8
        if not M & 15: sc -= 10
    if pm:
        if E & 0x50000000 == 0x50000000: sc -= 12
        if E & 0x64000000 == 0x64000000: sc -= 8
        if not E & 0xF0000000: sc += 10
    occ = M | K | E | EK
    a = 0
    for s in _bits(M): a |= UPM[s]
    b = 0
    for s in _bits(K): b |= ALM[s]
    mm = (a & ~occ).bit_count() + (b & ~occ).bit_count()
    a = 0
    for s in _bits(E): a |= DNM[s]
    b = 0
    for s in _bits(EK): b |= ALM[s]
    eo = (a & ~occ).bit_count() + (b & ~occ).bit_count()
    sc += 3 * (mm - eo)
    own, foe = M | K, E | EK
    cn = 0
    for s in _bits(M):
        for t in DN[s]:
            if own >> t & 1: cn += 1; break
    for s in _bits(E):
        for t in UP[s]:
            if foe >> t & 1: cn -= 1; break
    sc += 3 * cn
    po = any(s >= 24 and any(not occ >> t & 1 for t in UP[s]) for s in _bits(M))
    pf = any(s < 8 and any(not occ >> t & 1 for t in DN[s]) for s in _bits(E))
    sc += 22 * po - 10 * pf
    if np_ <= 10 and (mt >= 40 and pk or mt <= -40 and ek):
        A = E | EK if mt > 0 else M | K
        sc += (10 * (A & EDGE).bit_count() - 8 * (A & CENT).bit_count()) * (1 if mt > 0 else -1)
    if nc >= 20:
        sc = sc * (44 - nc) // 24
    return sc

INF = 10 ** 9
MATE = 1000000
SOFT = 6300
HARD = 10500
TT = {}
KILL = [None] * 128
HIST = [[[0] * 32 for _ in range(32)] for _ in range(2)]
NODES = 0

class Abort(Exception):
    pass

def _any_quiet(M, K, E, EK):
    occ = M | K | E | EK
    for s in _bits(M):
        for t in UP[s]:
            if not occ >> t & 1: return True
    for s in _bits(K):
        for t in ALL[s]:
            if not occ >> t & 1: return True
    return False

def qs(M, K, E, EK, nc, ply, al, be, gp):
    global NODES
    NODES += 1
    if NODES > HARD: raise Abort
    if nc >= 40: return 0
    caps = gen_caps(M, K, E, EK)
    if caps:
        caps.sort(key=lambda c: -(100 * c[1] + 300 * c[2] + 500 * c[3]))
        best = -INF
        for path, cm, ck, pr in caps:
            sc = -qs(*make(M, K, E, EK, path), 0, ply + 1, -be, -al, gp + 1)
            if sc > best: best = sc
            if sc > al: al = sc
            if al >= be: break
        return best
    if not _any_quiet(M, K, E, EK):
        return ply - MATE
    if gp >= 400: return 0
    return ev(M, K, E, EK, nc, al, be)

def search(M, K, E, EK, nc, ply, depth, al, be, ext, gp):
    global NODES
    if depth <= 0:
        return qs(M, K, E, EK, nc, ply, al, be, gp)
    NODES += 1
    if NODES > HARD: raise Abort
    if nc >= 40: return 0
    pv = be - al > 1
    key = M | K << 32 | E << 64 | EK << 96 | (nc if nc >= 20 else 0) << 128
    ent = TT.get(key)
    ttm = None
    if ent:
        ttm = ent[3]
        if ent[0] >= depth:
            if ent[1] == 0: return ent[2]
            if ent[1] == 1 and ent[2] >= be: return ent[2]
            if ent[1] == 2 and ent[2] <= al: return ent[2]
    caps = gen_caps(M, K, E, EK)
    se = None
    if caps:
        scored = [(10000000 if p == ttm else 100 * cm + 300 * ck + 500 * pr, p)
                  for p, cm, ck, pr in caps]
    else:
        q = gen_quiet(M, K, E, EK)
        if not q: return ply - MATE
        if not pv and depth <= 2:
            se = ev(M, K, E, EK, nc, al - 135, be + 135 * depth)
            if abs(be) < 900000:
                v = se - 135 * depth
                if v >= be: return v
        kil = KILL[ply]
        scored = []
        for p, pr in q:
            if p == ttm: v = 10000000
            elif pr: v = 1048576
            elif p == kil: v = 262144
            else: v = HIST[ply & 1][p[0]][p[1]]
            scored.append((v, p))
    scored.sort(key=lambda x: -x[0])
    single = len(scored) == 1
    al0 = al
    best, bestm = -INF, None
    fut = se is not None and depth == 1 and se + 130 <= al
    for i, (v, path) in enumerate(scored):
        is_kil = path == KILL[ply]
        is_pr = path[-1] >= 28 and ((M >> path[0]) & 1)
        if fut and i > 0 and not is_pr and not is_kil:
            continue
        child = make(M, K, E, EK, path)
        cnc = 0 if caps else nc + 1
        cd, cext = depth - 1, ext
        if single and ext < 8 and ply < 26:
            cd, cext = depth, ext + 1
        if i == 0:
            sc = -search(*child, cnc, ply + 1, cd, -be, -al, cext, gp + 1)
        else:
            red = 0
            if not caps and depth >= 3 and i + 1 >= 4 and not is_pr and not is_kil:
                red = 2 if (depth >= 5 and i + 1 >= 7) else 1
            sc = -search(*child, cnc, ply + 1, cd - red, -al - 1, -al, cext, gp + 1)
            if red and sc > al:
                sc = -search(*child, cnc, ply + 1, cd, -al - 1, -al, cext, gp + 1)
            if sc > al and sc < be:
                sc = -search(*child, cnc, ply + 1, cd, -be, -al, cext, gp + 1)
        if sc > best: best, bestm = sc, path
        if sc > al: al = sc
        if al >= be:
            if not caps:
                KILL[ply] = path
                HIST[ply & 1][path[0]][path[1]] += depth * depth
            break
    flag = 2 if best <= al0 else (1 if best >= be else 0)
    TT[key] = (depth, flag, best, bestm)
    return best

def _root_order(M, K, E, EK, caps, prev):
    if caps:
        scored = [(100 * cm + 300 * ck + 500 * pr, p) for p, cm, ck, pr in caps]
    else:
        scored = []
        for p, pr in gen_quiet(M, K, E, EK):
            scored.append((1048576 if pr else HIST[0][p[0]][p[1]], p))
    scored.sort(key=lambda x: -x[0])
    paths = [p for v, p in scored]
    if prev in paths:
        paths.remove(prev)
        paths.insert(0, prev)
    return paths

def choose(board, side, nc, plies, legal=None):
    global NODES, KILL
    BM = BK = WM = WK = 0
    for i, ch in enumerate(board):
        if ch == 'b': BM |= 1 << i
        elif ch == 'B': BK |= 1 << i
        elif ch == 'w': WM |= 1 << i
        elif ch == 'W': WK |= 1 << i
    if side == 'b':
        M, K, E, EK = BM, BK, WM, WK
        wf = False
    else:
        M, K, E, EK = flip(WM), flip(WK), flip(BM), flip(BK)
        wf = True
    caps = gen_caps(M, K, E, EK)
    if caps:
        allm = [c[0] for c in caps]
    else:
        allm = [q[0] for q in gen_quiet(M, K, E, EK)]
    if not allm:
        return legal[0] if legal else 'a1a1'
    path = allm[0]
    if len(allm) > 1:
        if len(TT) > 180000: TT.clear()
        KILL = [None] * 128
        for par in HIST:
            for row in par:
                for j in range(32):
                    row[j] >>= 1
        NODES = 0
        prev = None
        for depth in range(1, 28):
            ordered = _root_order(M, K, E, EK, caps, prev)
            cur, cur_sc, al = None, -INF, -INF
            try:
                for i, pth in enumerate(ordered):
                    child = make(M, K, E, EK, pth)
                    cnc = 0 if caps else nc + 1
                    if i == 0:
                        sc = -search(*child, cnc, 1, depth - 1, -INF, INF, 0, plies + 1)
                    else:
                        sc = -search(*child, cnc, 1, depth - 1, -al - 1, -al, 0, plies + 1)
                        if sc > al:
                            sc = -search(*child, cnc, 1, depth - 1, -INF, -al, 0, plies + 1)
                    if sc > cur_sc: cur_sc, cur = sc, pth
                    if sc > al: al = sc
            except Abort:
                if cur is not None: path = cur
                break
            path = cur
            prev = cur
            if depth >= 2 and NODES >= SOFT:
                break
    name = ''.join(NAME[FLIP[s] if wf else s] for s in path)
    if legal and name not in legal:
        name = legal[0]
    return name

def main():
    global HIST
    u = urlparse(os.environ['MAKEFUN_ENV_URL'])
    conn = HTTPConnection(u.hostname, u.port or 80, timeout=30)
    def post(path, obj):
        nonlocal conn
        body = json.dumps(obj)
        for _ in range(3):
            try:
                conn.request('POST', path, body, {'Content-Type': 'application/json'})
                return json.loads(conn.getresponse().read())
            except Exception:
                try: conn.close()
                except Exception: pass
                conn = HTTPConnection(u.hostname, u.port or 80, timeout=30)
        raise RuntimeError('env unreachable')
    g = None
    while True:
        r = post('/game', {})
        if r.get('status') == 'done':
            return
        if r.get('game') != g:
            g = r.get('game')
            TT.clear()
            HIST = [[[0] * 32 for _ in range(32)] for _ in range(2)]
        while r.get('status') == 'your_move':
            pos = r['position'].split()
            mv = choose(pos[0], pos[1], int(pos[2]), r.get('plies', 0), r.get('legal_moves'))
            r = post('/move', {'game': g, 'move': mv})

if __name__ == '__main__':
    main()
