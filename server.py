import socket
import threading

HOST = "127.0.0.1"
PORT = 65432

# everyone who is logged in: {username: connection}
clients = {}
clients_lock = threading.Lock()   # so two threads don't change clients at the same time


# sends a message to every logged in user except exclude_conn (usually the sender)
def broadcast(message, exclude_conn=None):
    # copy the connections first so we don't hold the lock while sending
    with clients_lock:
        connections = list(clients.values())
    for user_conn in connections:
        if user_conn != exclude_conn:
            try:
                user_conn.sendall((message + "\n").encode())
            except OSError:
                pass   # that user already left, skip them


# each client gets its own thread running this
def handle_client(conn, addr):
    name = threading.current_thread().name
    username = None
    buffer = ""
    print(f"[{name}] connected {addr}")

    try:
        while True:
            data = conn.recv(1024)
            if data == b"":   # client closed the connection
                break

            # TCP can split or join messages, so only handle full lines ending in \n
            buffer += data.decode()
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                message = line.strip()
                if not message:
                    continue

                print(f"[{name}] received from {addr}: {message}")
                parts = message.split(" ", 1)
                command = parts[0].upper()
                arg = parts[1].strip() if len(parts) > 1 else ""

                # LOGIN <username>
                if command == "LOGIN":
                    if username is not None:
                        conn.sendall(b"ERROR Already logged in\n")
                    elif not arg or " " in arg:
                        conn.sendall(b"ERROR Invalid or empty username\n")
                    else:
                        with clients_lock:
                            if arg in clients:
                                conn.sendall(b"ERROR Username already taken\n")
                                continue   # skip the welcome below
                            clients[arg] = conn
                            username = arg

                        conn.sendall(f"OK Welcome {username}\n".encode())
                        print(f"JOINED {username}")
                        broadcast(f"JOINED {username}", exclude_conn=conn)

                # every other command needs a login first
                elif username is None:
                    conn.sendall(b"ERROR Must LOGIN first\n")

                # LIST -> USERS name1,name2,...
                elif command == "LIST":
                    with clients_lock:
                        user_list = ",".join(clients.keys())
                    conn.sendall(f"USERS {user_list}\n".encode())

                # MSG <text> goes to everyone else
                elif command == "MSG":
                    if not arg:
                        conn.sendall(b"ERROR Message cannot be empty\n")
                    else:
                        broadcast(f"MSG {username} {arg}", exclude_conn=conn)

                # PM <username> <text> goes to one user only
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

                # QUIT -> say goodbye, the finally block does the cleanup
                elif command == "QUIT":
                    conn.sendall(b"OK Goodbye\n")
                    return

                else:
                    conn.sendall(f"ERROR Unknown command '{command}'\n".encode())

    # sudden disconnect or bytes that aren't text
    except (OSError, UnicodeDecodeError) as e:
        print(f"[{name}] error with {addr}: {e}")
    finally:
        # take the user off the list and tell everyone they left
        if username:
            with clients_lock:
                del clients[username]
            print(f"LEFT {username}")
            broadcast(f"LEFT {username}", exclude_conn=conn)
        conn.close()
        print(f"[{name}] finished {addr} (active threads: {threading.active_count()})")


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)   # TCP
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # lets us restart on the same port right away
    server.bind((HOST, PORT))
    server.listen()
    print(f"Server is listening on {HOST}:{PORT}")

    try:
        while True:
            conn, addr = server.accept()
            # new thread for every client so nobody has to wait
            thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            thread.start()
    except KeyboardInterrupt:   # Ctrl+C
        print("\nServer is stopping...")
    finally:
        server.close()


if __name__ == "__main__":
    start_server()
