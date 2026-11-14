import socket 
import threading

HOST = "127.0.0.1"   
PORT = 65432      

#Adding a dictionary
clients = {}

def handle_client(conn, addr):
    name = threading.current_thread().name
    print(f"[{name}] connected {addr}")
    username = None

    try:
        while True:
            data = conn.recv(1024)          
            if data == b"":                 
                break

        for line in data.decode().splitlines():
            print(f"[{name}] received from {addr}: {line}")
            section = line.split(" ",1)
            command = section[0]
            text = section[1] if len(section)>1 else ""

            if command == "LOGIN":
                if not text or text in clients:
                    conn.sendall(b"ERROR Invalid or taken username\n")
                else:
                    username = text
                    clients[username] = conn
                    conn.sendall(f"OK Welcome {username}\n".encode())
                    for user, c in clients.items():
                        if user != username:
                            c.sendall(f"JOINED {username}\n".encode())
            elif command == "MSG" and username:
                for user, c in clients.items():
                        if user != username:
                            c.sendall(f"MSG {username}\n".encode())
            elif command == "LIST" and username:
                users = ",".join(clients.keys())
                conn.sendall(f"USERS {users}\n".encode())
            elif command == "QUIT":
                return
            else:
                conn.sendall(b"ERROR Invalid command or not logged in\n") #last condition shows that an error has occured
        

    except (ConnectionResetError, ConnectionAbortedError, UnicodeDecodeError) as e:
        print(f"[{name}] error with {addr}: {e}")
    finally:
        if username in clients:
            del clients[username]
            for x in clients.values():
                x.sendall(f"LEFT {username}\n".encode())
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
