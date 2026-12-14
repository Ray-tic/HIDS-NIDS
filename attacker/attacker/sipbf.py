import socket, re, hashlib, uuid
S, U, L = "172.16.40.10", "1001", "192.168.171.20"
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind((L, 5060)); s.settimeout(3)
h = lambda x: hashlib.md5(x.encode()).hexdigest()
def reg(cid, seq, auth=""):
    m = (f"REGISTER sip:{S} SIP/2.0\r\nVia: SIP/2.0/UDP {L}:5060;branch=z9hG4bK{uuid.uuid4().hex[:10]};rport\r\n"
         f"Max-Forwards: 70\r\nFrom: <sip:{U}@{S}>;tag={cid[:8]}\r\nTo: <sip:{U}@{S}>\r\n"
         f"Call-ID: {cid}\r\nCSeq: {seq} REGISTER\r\nContact: <sip:{U}@{L}:5060>\r\n{auth}Content-Length: 0\r\n\r\n")
    s.sendto(m.encode(), (S, 5060)); return s.recv(4096).decode()
for i in range(12):
    cid = uuid.uuid4().hex
    p = dict(re.findall(r'(realm|nonce|opaque)="([^"]*)"', reg(cid, 1)))
    resp = h(h(U + ":" + p["realm"] + ":faux" + str(i)) + ":" + p["nonce"] + ":00000001:abc:auth:" + h("REGISTER:sip:" + S))
    auth = ('Authorization: Digest username="%s", realm="%s", nonce="%s", uri="sip:%s", response="%s", '
            'algorithm=MD5, cnonce="abc", opaque="%s", qop=auth, nc=00000001\r\n') % (U, p["realm"], p["nonce"], S, resp, p.get("opaque", ""))
    print(i + 1, reg(cid, 2, auth).split("\r\n")[0])
