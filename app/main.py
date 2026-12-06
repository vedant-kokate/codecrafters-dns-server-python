import socket
import sys

UPSTREAM_TIMEOUT = 2  # seconds to wait for the resolver before answering SERVFAIL


def name_end(packet, offset):
    while packet[offset]:
        if packet[offset] & 0xC0 == 0xC0:
            return offset + 2
        offset += packet[offset] + 1
    return offset + 1


def decode_name(packet, offset):
    name = bytearray()
    end = None

    while True:
        length = packet[offset]
        if length & 0xC0 == 0xC0:
            if end is None:
                end = offset + 2
            offset = ((length & 0x3F) << 8) | packet[offset + 1]
        elif length == 0:
            return bytes(name + b"\x00"), end or offset + 1
        else:
            name.extend(packet[offset:offset + length + 1])
            offset += length + 1


def servfail(packet, question_end):
    response = bytearray(packet[:question_end])
    response[2] = 0x80 | (packet[2] & 0x79)  # QR=1, keep the opcode and RD bits
    response[3] = 0x02  # RCODE 2: server failure
    response[6:12] = b"\x00" * 6  # no answer, authority or additional records
    return bytes(response)


def create_response(packet, resolver):
    questions = []
    position = 12

    for _ in range(int.from_bytes(packet[4:6], "big")):
        end = name_end(packet, position) + 4
        questions.append((position, end))
        position = end

    response = bytearray(packet[:position])
    answer_count = 0

    for index, (start, end) in enumerate(questions):
        name, encoded_end = decode_name(packet, start)
        query = bytearray(packet[:12] + name + packet[encoded_end:end])
        query[4:6] = b"\x00\x01"
        query[6:12] = b"\x00" * 6

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as upstream:
            upstream.settimeout(UPSTREAM_TIMEOUT)
            upstream.sendto(query, resolver)
            try:
                data, _ = upstream.recvfrom(512)
            except socket.timeout:
                return servfail(packet, position)

        if index == 0:
            response[2:4] = data[2:4]

        count = int.from_bytes(data[6:8], "big")
        section_start = 12
        for _ in range(int.from_bytes(data[4:6], "big")):
            section_start = name_end(data, section_start) + 4
        section = bytearray(data[section_start:])
        position = section_start

        for _ in range(count):
            owner_end = name_end(data, position)
            name_position = position

            while name_position < owner_end:
                length = data[name_position]
                if length & 0xC0 == 0xC0:
                    pointer = ((length & 0x3F) << 8) | data[name_position + 1]
                    if 12 <= pointer < 12 + end - start:
                        target = start + pointer - 12
                        offset = name_position - section_start
                        section[offset:offset + 2] = (0xC000 | target).to_bytes(2, "big")
                    break
                if length == 0:
                    break
                name_position += length + 1

            length = int.from_bytes(data[owner_end + 8:owner_end + 10], "big")
            position = owner_end + 10 + length

        response.extend(section)
        answer_count += count

    response[0:2] = packet[0:2]
    response[4:6] = len(questions).to_bytes(2, "big")
    response[6:8] = answer_count.to_bytes(2, "big")
    response[8:12] = b"\x00" * 4
    return bytes(response)


def main():
    host, port = sys.argv[2].rsplit(":", 1)
    resolver = (host, int(port))

    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind(("127.0.0.1", 2053))

    while True:
        packet, client = server.recvfrom(512)
        server.sendto(create_response(packet, resolver), client)


if __name__ == "__main__":
    main()