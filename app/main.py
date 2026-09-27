import socket

def get_other_parts(buff):
    other_parts = buff[12:]
    print(f"Other parts: {other_parts}")
    i = 0
    while i < len(other_parts):
        length = other_parts[i]
        if length == 0:
            print("Length is zero, stopping.")
            break
        print(f"Length: {length}")
        i += 1
        if i + length > len(other_parts):
            print("Error: Length exceeds buffer size.")
            break
        part = other_parts[i:i + length]
        print(f"Part: {part}")
        i += length
    return other_parts

def get_header(buff):
    return buff[:2] + b'\x80\x00' + b'\x00' * 8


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
            get_other_parts(buf)
            udp_socket.sendto(response, source)
        except Exception as e:
            print(f"Error receiving data: {e}")
            break

if __name__ == "__main__":
    main()
