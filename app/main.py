import socket

def get_answer_bytes(arr):
    response = b''
    response += bytes([len(arr[0])]) + arr[0].encode()
    response += bytes([len(arr[1])]) + arr[1].encode()
    response += bytes([0x00, 0x01])  # Type A
    response += bytes([0x00, 0x01])  # Class IN
    response += bytes([0x00, 0x00, 0x00, 0x3C])  # TTL (60 seconds)
    response += bytes([0x00, 0x04])  # Data length (4 bytes for IPv4)
    response += bytes(map(int, arr[3].split('.')))  # IP address
    return response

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
    answer = get_answer_bytes(["codecrafters", "io", 1, 1, "8.8.8.8"])
    response += answer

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