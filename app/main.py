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
    response[6] = buff[4]
    response[7] = buff[5]
    response[8] = 0x00
    response[9] = 0x00
    response[10] = 0x00
    response[11] = 0x00
    domains = []
    print("Response:", response)
    for text in response[12:].split(b'\x00'):
        if len(text) > 5:
            domains.append(text)
    if len(domains) > 1:
        print("Removing last two bytes from second domain")
        domains[1] = domains[1][1:-2]
        domains[1] = domains[1] + domains[0][4:]
        print("New second domain:", domains[1])
        # b'\x03def\x11longassdomainname\x03com\x00'
        # b'\x03def\x11longassdomainname\x03com'
    print("Domains:", domains)
    for domain in domains:
        answer_bytes = get_answer_bytes(domain + b'\x00', "8.8.8.8")
        response.extend(answer_bytes)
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