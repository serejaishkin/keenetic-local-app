#!/usr/bin/env python3
"""Проверка гипотезы алгоритма входа KeeneticOS 5.2 (ndw4) на записанном обмене из HAR.
Нужен: pip install argon2-cffi
Запуск: python3 verify_ndw4.py   (спросит пароль admin; ничего в сеть не отправляет)
Файл содержит данные записанного входа: не публикуйте его (по ним можно подбирать пароль)."""
import base64, getpass, hashlib, hmac, itertools, json, sys
from argon2.low_level import hash_secret_raw, Type
T = {
 "req1": "{\"login\":\"admin\",\"nonce\":\"33ZiUCdfYFmUpWY8NjyYNg==\"}",
 "req2": "{\"login\":\"admin\",\"nonce\":\"33ZiUCdfYFmUpWY8NjyYNg==@e93e07742128e9b%xNEx5k4N\",\"proof\":\"Y4no2azuIGf5aZifPut9QH50jmJfBtKTE7QckPdwafBZ/9yeTYWROOHIGBnkjk5IpzZPYq9GGSrRP7rVvGAO1g==\"}",
 "req3": "{\"login\":\"admin\",\"nonce\":\"33ZiUCdfYFmUpWY8NjyYNg==@e93e07742128e9b%xNEx5k4N\",\"signature-proof\":\"BwYZOB5hrsDV8eFvlPp3P9oSnCIg6sputVKkiay5Mck6BT22N6ZXYFCU+U9TCFvWpbEQBeNRmOYnjSJcf4EeWw==\"}",
 "srv1": "{\"salt\":\"bd3O/ky4a9ZXE8dUnsWRsw==\",\"nonce\":\"33ZiUCdfYFmUpWY8NjyYNg==@e93e07742128e9b%xNEx5k4N\",\"iter\":2,\"memcost\":8}",
 "srv2": "{\"signature\":\"3EIEOu9XoDje21iWE5W2pkY9U/6v8GrPrr0L9ZWU4qaEe9fDewtagJBpauPcmg9UrwHGJD4FMPe3B0paQ4QudA==\"}"
}
pw = getpass.getpass("Пароль admin: ").encode()
srv1 = json.loads(T["srv1"]); r1 = json.loads(T["req1"]); r2 = json.loads(T["req2"]); r3 = json.loads(T["req3"])
login = r1["login"]; cn = r1["nonce"]; en = srv1["nonce"]
salt = base64.b64decode(srv1["salt"]); it = srv1["iter"]; mc = srv1["memcost"]
proof = base64.b64decode(r2["proof"]); ssig = base64.b64decode(json.loads(T["srv2"])["signature"]); sproof = base64.b64decode(r3["signature-proof"])
H = lambda b: hashlib.sha512(b).digest()
def HM(k, m): return hmac.new(k, m, hashlib.sha512).digest()
xor = lambda a, b: bytes(x ^ y for x, y in zip(a, b))
comps = {"login": login, "cn": cn, "en": en, "salt": srv1["salt"], "iter": str(it), "mc": str(mc),
         "srv": T["srv1"], "req1": T["req1"], "req2n": json.dumps({"login": login, "nonce": en}, separators=(",", ":")), "tail": en.split("@", 1)[1]}
seps = ["", ",", ":", "|", "\n", " ", "@", "&", ";"]
found = False
for hlen in (64, 32):
  for typ in (Type.ID, Type.I, Type.D):
    for lanes in (1,):
      for sname, sval in (("rawsalt", salt), ("b64salt", srv1["salt"].encode())):
        try: sp = hash_secret_raw(pw, sval, it, mc, lanes, hlen, typ)
        except Exception as e: continue
        for kname, ks in (("sp", sp),):
          for cc in (b"NDW4 Interactive Client Key", b"NDW4 Interactive Client Key\0"):
            for order in (0, 1):
              ck = HM(ks, cc) if order == 0 else HM(cc, ks)
              stored = H(ck)
              for n in (1, 2, 3, 4):
                for names in itertools.permutations(comps, n):
                  for sep in seps:
                    am = sep.join(comps[x] for x in names).encode()
                    cs = HM(stored, am)
                    if xor(ck, cs) == proof:
                      print("НАЙДЕНО: argon2 len=%d type=%s salt=%s order=%d const=%r authmessage=%s sep=%r" % (hlen, typ, sname, order, cc, names, sep))
                      sk = HM(HM(ks, b"NDW4 Interactive Server Key") if order == 0 else HM(b"NDW4 Interactive Server Key", ks), am)
                      print(" подпись сервера совпала:", sk == ssig)
                      cands = {"HM(stored,ssig)": HM(stored, ssig), "HM(ck,ssig)": HM(ck, ssig), "HM(ks,ssig)": HM(ks, ssig), "H(ssig)": H(ssig),
                               "HM(ck,am+ssig)": HM(ck, am + ssig), "HM(stored,am+ssig)": HM(stored, am + ssig), "ck^ssig": xor(ck, ssig), "proof^ssig": xor(proof, ssig),
                               "HM(ssig,am)": HM(ssig, am), "HM(sk,ssig)": HM(sk, ssig), "HM(ck,proof)": HM(ck, proof), "HM(stored,proof)": HM(stored, proof), "HM(sk,am+proof)": HM(sk, am + proof),
                               "ck^HM(stored,ssig)": xor(ck, HM(stored, ssig)), "ck^HM(sk,ssig)": xor(ck, HM(sk, ssig)), "ck^HM(sk,am)": xor(ck, HM(sk, am))}
                      hit = [k for k, v in cands.items() if v == sproof]
                      print(" signature-proof совпал с:", hit or "ничего из проверенных")
                      found = True
                      sys.exit(0)
print("Не найдено. Проверьте пароль (регистр/раскладка) и пришлите вывод.") if not found else None
