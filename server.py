import socket 
import threading

HOST = "127.0.0.1"   
PORT = 65432      

clients = {}
clients_lock = threading.Lock()

def broadcast(message, exclude_conn=None):
    with clients_lock:
        for user_conn in list(clients.values()):
            if user_conn != exclude_conn:
                try:
                    user_conn.sendall((message + "\n").encode())
                except OSError:
                    pass

def handle_client(conn, addr):
    name = threading.current_thread().name
    username = None
    print(f"[{name}] connected {addr}")

    try:
        while True:
            data = conn.recv(1024)          
            if data == b"":                 
                break
            
            for line in data.decode().splitlines():
                message = line.strip()
                if not message:
                    continue
    
                print(f"[{name}] received from {addr}: {message}")
                parts = message.split(" ", 1)
                command = parts[0].upper()
                arg = parts[1].strip() if len(parts) > 1 else ""
                    
                #When the user logs in
                if command == "LOGIN":
                    if username is not None:
                        conn.sendall(b"ERROR Already logged in\n") #handling the error of having already logged in
                    elif not arg or " " in arg:
                        conn.sendall(b"ERROR Invalid or empty username\n") #Invalid username error
                    else:
                        with clients_lock:
                            if arg in clients:
                                conn.sendall(b"ERROR Username already taken\n") #username already taken
                                continue
                            clients[arg] = conn
                            username = arg
    
                        conn.sendall(f"OK Welcome {username}\n".encode())
                        print(f"JOINED {username}")
                        broadcast(f"JOINED {username}", exclude_conn=conn)
                    
                elif username is None:
                    conn.sendall(b"ERROR Must LOGIN first\n")
    
                #To list the online users:
                elif command == "LIST":
                    with clients_lock:
                        user_list = ",".join(clients.keys())
                    conn.sendall(f"USERS {user_list}\n".encode())
    
                #broadcasting the message to users
                elif command == "MSG":
                    if not arg: #If the message was empty
                        conn.sendall(b"ERROR Message cannot be empty\n") 
                    else:
                        broadcast(f"MSG {username} {arg}", exclude_conn=conn)
    
                #Private (one-to-one) message to a single user
                elif command == "PM":
                    pm_parts = arg.split(" ", 1)
                    if len(pm_parts) < 2:
                        conn.sendall(b"ERROR Usage: PM <username> <message>\n")
                    else:
                        target, text = pm_parts
                        with clients_lock:
                            target_conn = clients.get(target)
                        if target_conn is None:
                            conn.sendall(f"ERROR User '{target}' is not online\n".encode())
                        else:
                            try:
                                target_conn.sendall(f"PM {username} {text}\n".encode())
                            except OSError:
                                conn.sendall(f"ERROR Could not deliver message to '{target}'\n".encode())

                #Quitting and disconnection
                elif command == "QUIT":
                    conn.sendall(b"OK Goodbye\n")
                    return
    
                #Handling an unknown command error
                else:
                    conn.sendall(f"ERROR Unknown command '{command}'\n".encode())


    except (ConnectionResetError, ConnectionAbortedError, UnicodeDecodeError) as e:
        print(f"[{name}] error with {addr}: {e}")
    finally:
        if username:
            with clients_lock:
                if clients.get(username) == conn:
                    del clients[username]
            print(f"LEFT {username}")
            broadcast(f"LEFT {username}", exclude_conn=conn)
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
