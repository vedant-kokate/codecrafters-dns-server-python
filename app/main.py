import socket

def get_other_parts(buff):
    return [buff[12:]]

def get_header(buff):
    return [buff[:2], b'\x80\x00'] + [b'\x00'] * 8


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    # TODO: Uncomment the code below to pass the first stage
    
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(("127.0.0.1", 2053))
    
    while True:
        try:
            buf, source = udp_socket.recvfrom(512)
            response = get_header(buf)
            response += get_other_parts(buf)
            print("res",response)
            response[8] = (1).to_bytes(1, 'big')
            response = b''.join(response)
            udp_socket.sendto(response, source)
        except Exception as e:
            print(f"Error receiving data: {e}")
            break

if __name__ == "__main__":
    main()
