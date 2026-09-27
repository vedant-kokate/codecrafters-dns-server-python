import socket

def get_header(buff):
    # header_arr = [buff[i:i+2] for i in range(0, 12, 2)]
    # response = []
    # for byte in header_arr:
    #     response.append(int.from_bytes(byte, byteorder='big'))
    # print(f"Header: {response}")
    # return response
    return buff[:12]


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    # TODO: Uncomment the code below to pass the first stage
    
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(("127.0.0.1", 2053))
    
    while True:
        try:
            buf, source = udp_socket.recvfrom(512)
            ID = buf[:2]
            response = ID + b'\x80\x00' + b'\x00' * 8
            udp_socket.sendto(response, source)
        except Exception as e:
            print(f"Error receiving data: {e}")
            break

if __name__ == "__main__":
    main()
