
import socket

HOST = "127.0.0.1"
PORT = 65432

def start_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client.connect((HOST, PORT))
        print("Connected to the server!")

        while True:
            message = input("Enter a message (or 'quit' to exit): ")

            if message.lower() == "quit":
                break

            client.sendall(message.encode())
            print("Message sent!")

    except ConnectionRefusedError:
        print("Could not connect to the server.")

    except (ConnectionResetError, BrokenPipeError):
        print("Connection lost.")

    finally:
        client.close()
        print("Disconnected from the server.")


if __name__ == "__main__":
    start_client()
