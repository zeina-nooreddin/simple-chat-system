import socket 
import threading

HOST = "127.0.0.1"   
PORT = 65432      


def handle_client(conn, addr):
    name = threading.current_thread().name
    print(f"[{name}] connected {addr}")

    try:
        while True:
            data = conn.recv(1024)          
            if data == b"":                 
                break

            message = data.decode().strip()
            print(f"[{name}] received from {addr}: {message}")

            #including the formatting of the message that proceeds LOGIN
            if message.startswith("LOGIN"):
                username = message.split(" ",1)[1]
                conn.sendall(f"OK Welcome {username}\n".encode())

    except (ConnectionResetError, ConnectionAbortedError, UnicodeDecodeError) as e:
        print(f"[{name}] error with {addr}: {e}")
    finally:
        conn.close()
        print(f"[{name}] finished {addr} (active threads: {threading.active_count()})")


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)   
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  
    server.bind((HOST, PORT))   
    server.listen()             
    print(f"Server is listening on {HOST}:{PORT}")

    try:
        while True:
            conn, addr = server.accept()   
            thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            thread.start()                  
    except KeyboardInterrupt:
        print("\nServer is stopping...")   
    finally:
        server.close()


if __name__ == "__main__":
    start_server()
