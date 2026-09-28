import socket

def get_answer_bytes(domain, ip_str):
    response = bytearray()
    response.extend(domain)
    response.extend([0x00, 0x01])
    response.extend([0x00, 0x01])
    response.extend([0x00, 0x00, 0x00, 0x3C])
    response.extend([0x00, 0x04])
    ip_bytes = [int(part) for part in ip_str.split('.')]
    response.extend(ip_bytes)
    return bytes(response)

def create_response(buff):
    response = bytearray(buff)
    print("QR", response[2])
    # Set QR bit to 1 (Response flag)
    opcode = (buff[2] >> 3) & 0x0F
    rd = buff[2] & 0x01
    response[2]= (1 << 7) | (opcode << 3) | rd
    rcode = 0 if opcode == 0 else 4
    response[3] = rcode
    
    # Fix QDCOUNT (Bytes 4-5) -> 1 question
    response[4] = buff[4]
    response[5] = buff[5]
    
    # Fix ANCOUNT (Bytes 6-7) -> 1 answer
    response[6] = 0x00
    response[7] = 0x01
    response[8] = 0x00
    response[9] = 0x00
    response[10] = 0x00
    response[11] = 0x00
    i = 12
    while True:
        length = response[i]

        if length == 0:
            i += 1
            break

        if length & 0xC0 == 0xC0:
            # compression pointer
            pointer = ((length & 0x3F) << 8) | response[i + 1]
            # parse domain starting at `pointer`
            i += 2
            break

        label = response[i + 1:i + 1 + length]
        print("Label:", label)
        answer_bytes = get_answer_bytes(label, "8.8.8.8")
        response.extend(answer_bytes)
        i += 1 + length

    return bytes(response)

def main():
    print("Logs from your program will appear here!")
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(("127.0.0.1", 2053))
    
    while True:
        try:
            buf, source = udp_socket.recvfrom(512)
            response = create_response(buf)
            udp_socket.sendto(response, source)
        except Exception as e:
            print(f"Error receiving data: {e}")
            break

if __name__ == "__main__":
    main()