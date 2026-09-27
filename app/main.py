import socket

def create_response(buff):
    byte_list = list(buff)
    print(f"Received buffer: {byte_list}")
    byte_list[2] = 0x80
    byte_list[3] = 0x01
    byte_list[4] = 0x01
    return bytes(byte_list)



def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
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
