import socket
import threading    
from datetime import datetime

HOST = "127.0.0.1"
PORT = 65432

#This method continously listens to any incoming messages and formats them
def receive_message(client):
    buffer = " " #initialising the buffer 
    while True:
        try:
            data = client.recv(1024).decode() #Storing recieved data
            if not data: #exception handling
                print("\nServer closed the connection.")
                break

            buffer += data #incrementing the buffer to include the data
            while "\n" in buffer: #Creating a condition when having a new line
                line, buffer = buffer.split("\n",1)
                handle_message(line.strip())
        except (ConnectionResetError, OSError):
            break
            
#Returns the current time as HH:MM, shown next to each chat message
def current_time():
    return datetime.now().strftime("%H:%M")

#This method handles the incoming messages from the server amd parses them
def handle_message(line):
    if not line:
        return

    section = line.split(" ",1)
    command = section[0]
    data = section[1] if len(section)>1 else ""

    #Now to format the messages:
    if command == "OK":
        print(f"\n[Server]: {data}")
    elif command == "ERROR":
        print(f"\n[Error]: {data}")
    elif command == "MSG":
        msg_section = data.split(" ",1)
        if len(msg_section) == 2:
            sender, text = msg_section
            print(f"\n[{current_time()}] {sender}: {text}")
    elif command == "PM":
        pm_section = data.split(" ",1)
        if len(pm_section) == 2:
            sender, text = pm_section
            print(f"\n[{current_time()}] (private) {sender}: {text}")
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

    try:
        client.connect((HOST, PORT))
        print("Connected to the server!")
        #one thread listens for incoming messages while it waits for you to type.

        #Adding the LOGIN section
        while True:
            username = input("Enter your username: ")
            client.sendall(f"LOGIN {username}\n".encode())
            response = client.recv(1024).decode().strip()
            handle_message(response)
            if response.startswith("OK"):
                break

        threading.Thread(target=receive_message, args=(client,), daemon=True).start()


        while True:
            message = input("Enter a message ('/pm <name> <text>' for private, 'list', or 'quit'): ")
            if not message.strip(): #checking input
                    continue
            
            if message.lower() == "quit":
                client.sendall("QUIT\n".encode())
                break

            if message.lower() == "list":
                new_message = "LIST\n"
            elif message.lower().startswith("/pm "):
                new_message = f"PM {message[4:]}\n"
            else:
                new_message = f"MSG {message}\n"

            client.sendall(new_message.encode())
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
