import re

with open('networksfinals.txt', 'r', encoding='utf-8') as f:
    text = f.read().lower()
text = re.sub(r'\s+', ' ', text)

terms_to_check = [
    "manchester encoding",
    "differential manchester",
    "nrz",
    "nrzi",
    "aloha",
    "slotted aloha",
    "csma/cd",
    "csma/ca",
    "hidden node",
    "checksum",
    "parity",
    "lrc",
    "ip address",
    "dijkstra",
    "bellman",
    "fragmentation",
    "ip packet",
    "bit stuffing",
    "byte stuffing",
    "ethernet",
    "repeater",
    "hub",
    "mac address",
    "arp",
    "positive ack",
    "negative ack",
    "nack",
    "stop-and-wait",
    "go-back-n",
    "selective retransmission",
    "selective repeat",
    "sliding window",
    "flow control",
    "sequence number",
    "congestion window",
    "delayed ack",
    "fast retransmit",
    "round trip time",
    "rtt",
    "tcp",
    "udp",
    "private ip",
    "nat",
    "dns",
    "mx",
    "mail service",
    "rarp",
    "icmp",
    "switch",
    "cidr",
    "autonomous system",
    "bgp",
    "dhcp",
    "http",
    "proxy",
    "ipv4",
    "ipv6",
    "extension header",
    "icmpv6",
    "neighbo"
]

for t in terms_to_check:
    if t not in text:
        print(f"MISSING: {t}")
    # else:
    #    print(f"FOUND: {t}")

