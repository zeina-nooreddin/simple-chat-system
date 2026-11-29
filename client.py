import socket
import threading

HOST = "127.0.0.1"
PORT = 65432


def receive_message(reader):
    try:
        for line in reader:
            handle_message(line.strip())

        print("\nServer closed the connection.")

    except (ConnectionResetError, OSError):
        pass


def handle_message(line):
    if not line:
        return

    section = line.split(" ", 1)
    command = section[0]
    data = section[1] if len(section) > 1 else ""

    if command == "OK":
        print(f"\n[Server]: {data}")

    elif command == "ERROR":
        print(f"\n[Error]: {data}")

    elif command == "MSG":
        msg_section = data.split(" ", 1)

        if len(msg_section) == 2:
            sender, text = msg_section
            print(f"\n{sender}: {text}")

    elif command == "PM":
        msg_section = data.split(" ", 1)

        if len(msg_section) == 2:
            sender, text = msg_section
            print(f"\n[Private from {sender}]: {text}")

    elif command == "USERS":
        print(f"\n[Online Users]: {data}")

    elif command == "JOINED":
        print(f"\n* {data} has joined the chat!")

    elif command == "LEFT":
        print(f"\n* {data} has left the chat!")

    else:
        print(f"\n{line}")


def start_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    reader = None
    thread = None

    try:
        client.connect((HOST, PORT))
        print("Connected to the server!")

        reader = client.makefile("r", encoding="utf-8")

        # Keep asking until a valid username is accepted
        while True:
            username = input("Enter your username: ").strip()

            if not username:
                print("Username cannot be empty.")
                continue

            client.sendall(f"LOGIN {username}\n".encode())

            while True:
                response = reader.readline()

                if not response:
                    print("Server closed the connection.")
                    return

                response = response.strip()
                handle_message(response)

                command = response.split(" ", 1)[0]

                if command == "OK" or command == "ERROR":
                    break

            if command == "OK":
                break

            elif command == "ERROR":
                print("Please enter another valid username.")

        thread = threading.Thread(
            target=receive_message,
            args=(reader,),
            daemon=True
        )
        thread.start()

        print("\nType 'list' to view online users.")
        print("Type 'private' to send a private message.")
        print("Type 'quit' to exit.")

        while True:
            message = input("\nEnter a message: ").strip()

            # Prevent empty messages
            if not message:
                print("Message cannot be empty.")
                continue

            if message.lower() == "quit":
                client.sendall("QUIT\n".encode())
                break

            elif message.lower() == "list":
                new_message = "LIST\n"

            # Send a private message
            elif message.lower() == "private":
                recipient = input("Enter recipient username: ").strip()

                if not recipient:
                    print("Recipient username cannot be empty.")
                    continue

                text = input("Enter private message: ").strip()

                if not text:
                    print("Message cannot be empty.")
                    continue

                new_message = f"PM {recipient} {text}\n"

            else:
                new_message = f"MSG {message}\n"

            client.sendall(new_message.encode())
            print("Request sent!")

    except ConnectionRefusedError:
        print("Could not connect to the server.")

    except (ConnectionResetError, BrokenPipeError, OSError):
        print("Connection lost.")

    finally:
        try:
            client.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        if thread is not None:
            thread.join()

        if reader is not None:
            reader.close()

        client.close()
        print("Disconnected from the server.")


if __name__ == "__main__":
    start_client()
