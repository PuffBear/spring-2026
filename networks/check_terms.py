import re

with open('networksfinals.txt', 'r', encoding='utf-8') as f:
    text = f.read().lower()
text = re.sub(r'\s+', ' ', text)

points = {
    "Manchester Encoding, Differential Manchester Encoding, NRZ, NRZI": ["manchester", "differential manchester", "nrz", "nrzi"],
    "ALOHA and Slotted ALOHA": ["aloha", "slotted aloha"],
    "CSMA/CD and CSMA/CA": ["csma/cd", "csma/ca"],
    "Wireless Hidden Node Problem": ["hidden node"],
    "Checksum, Parity, LRC": ["checksum", "parity", "lrc"],
    "IP Addresses": ["ip address"],
    "Routing Algorithms – Dijkstra and Bellman Ford": ["dijkstra", "bellman ford", "bellman-ford"],
    "Fragmentation": ["fragmentation"],
    "IP Packet": ["ip packet"],
    "Bit/Byte Stuffing": ["bit stuffing", "byte stuffing"],
    "Ethernet protocol, repeater, hub, etc.": ["ethernet", "repeater", "hub"],
    "MAC Addresses": ["mac address"],
    "ARP": ["arp"],
    "Positive ACK and Negative ACK": ["positive ack", "negative ack", "nack"],
    "Stop-and-Wait": ["stop-and-wait", "stop and wait"],
    "Go-Back-N": ["go-back-n", "go back n"],
    "Selective Retransmission": ["selective retransmission", "selective repeat"],
    "Sliding Window Protocol": ["sliding window"],
    "Flow Control": ["flow control"],
    "ACK and Sequence Numbers (RDT concepts)": ["sequence number", "rdt"],
    "Congestion Window": ["congestion window", "cwnd"],
    "Delayed ACK": ["delayed ack"],
    "Fast Retransmit": ["fast retransmit"],
    "Round Trip Time (RTT) Estimation": ["round trip time", "rtt"],
    "TCP, UDP": ["tcp", "udp"],
    "UDP Checksum": ["udp checksum"],
    "Private IP Addresses": ["private ip"],
    "NAT": ["nat"],
    "DNS": ["dns"],
    "Mx (mail service)": ["mx "],
    "RARP": ["rarp"],
    "ICMP": ["icmp"],
    "Switches": ["switch"],
    "CIDR addressing": ["cidr"],
    "Autonomous Systems": ["autonomous system"],
    "BGP": ["bgp"],
    "DHCP": ["dhcp"],
    "HTTP": ["http"],
    "Proxy Server": ["proxy"],
    "Shortcomings of IPV4": ["shortcomings", "ipv4"],
    "IPV6 (packet structure, extension headers, IPv6 addresses, Network management, ICMPv6, Neighbour Discovery)": ["ipv6", "extension header", "icmpv6", "neighbo"]
}

missing = []
for point, terms in points.items():
    found_any = False
    for t in terms:
        if t in text:
            found_any = True
            # print(f"Found {t} for {point}")
    if not found_any:
        missing.append(point)
        
for point, terms in points.items():
    not_found = []
    for t in terms:
        if t not in text:
            not_found.append(t)
    if not_found:
        print(f"[MISSING PARTIAL] {point} -> missing: {not_found}")

print("===================")
print("MISSING MAIN POINTS:")
for m in missing:
    print(m)

