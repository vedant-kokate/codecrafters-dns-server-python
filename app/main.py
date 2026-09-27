import socket

def create_response(buff):
    response = bytearray(buff)
    
    # Set QR bit to 1 (Response flag)
    response[2] |= 0x80
    
    # Fix QDCOUNT (Bytes 4-5) -> 1 question
    response[4] = 0x00
    response[5] = 0x01
    
    # Fix ANCOUNT (Bytes 6-7) -> 1 answer
    response[6] = 0x00
    response[7] = 0x01
    print("response:", response)
    # # Append Answer Section
    # answer = (
    #     b'\xc0\x0c'          # Name pointer to byte 12 (Question name)
    #     b'\x00\x01'          # Type: A record
    #     b'\x00\x01'          # Class: IN
    #     b'\x00\x00\x00\x3c'  # TTL: 60s
    #     b'\x00\x04'          # RDLENGTH: 4 bytes
    #     b'\x08\x08\x08\x08'  # RDATA: IP 8.8.8.8
    # )
    
    # response.extend(answer)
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