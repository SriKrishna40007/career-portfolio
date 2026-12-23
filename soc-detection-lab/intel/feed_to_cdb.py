"""Convert a plain-text IP blocklist (e.g. abuse.ch Feodo Tracker) into a Wazuh CDB list.

Usage:
  python intel/feed_to_cdb.py --url https://feodotracker.abuse.ch/downloads/ipblocklist.txt --out malicious-ips
  python intel/feed_to_cdb.py --file samples/ipblocklist.txt --out malicious-ips
Copy the output to /var/ossec/etc/lists/malicious-ips, add <list>etc/lists/malicious-ips</list> to ossec.conf, restart the manager.
"""
from __future__ import annotations
import argparse, ipaddress, sys, urllib.request

SKIP_NETS = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8", "169.254.0.0/16", "0.0.0.0/8", "224.0.0.0/4")]


def parse(lines, source: str = "feed") -> dict[str, str]:
    out: dict[str, str] = {}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        token = line.split(",")[0].split()[0]
        try:
            ip = ipaddress.ip_address(token)
        except ValueError:
            continue
        if ip.version == 4 and any(ip in n for n in SKIP_NETS):
            continue  # never block internal ranges
        out[str(ip)] = source
    return dict(sorted(out.items(), key=lambda kv: ipaddress.ip_address(kv[0])))


def to_cdb(entries: dict[str, str]) -> str:
    return "".join(f"{ip}:{src}\n" for ip, src in entries.items())


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--url"); g.add_argument("--file")
    ap.add_argument("--source", default="abusech")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.url:
        with urllib.request.urlopen(a.url, timeout=30) as r:
            lines = r.read().decode("utf-8", "replace").splitlines()
    else:
        with open(a.file, encoding="utf-8") as f:
            lines = f.read().splitlines()
    entries = parse(lines, a.source)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(to_cdb(entries))
    print(f"wrote {len(entries)} IPs to {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
