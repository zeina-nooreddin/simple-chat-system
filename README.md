# simple-chat-system
SE239 Network Programming project: a simple TCP client–server chat system in python.

Several clients connect to one server over TCP, choose a username, and chat with each other. The server handles each client in its own thread so many users can be connected at the same time.

## Features

- Client-server architecture over TCP
- Multiple clients connected at once (one thread per client)
- Login with a username
- Public and one-to-one messaging
- List of online users
- Join / leave notifications
- Clean disconnect and basic error handling

## Requirements

- Python 3
- No external libraries. Uses the built-in `socket`, `threading`, `queue`, `tkinter` and `datetime` modules.
- Tkinter comes with the python.org installers for macOS and Windows. Check it with `python3 -m tkinter` (a small test window opens). On Linux: `sudo apt install python3-tk`.

## How to Run

1. Start the server first, in its own terminal:
   ```bash
   python3 server.py
   ```
   It prints `Server is listening on 127.0.0.1:65432`.
2. Start each client in a new terminal. Run it 3 times for 3 users.
   - Graphical client:
     ```bash
     python3 client_gui.py
     ```
   - Console client (optional, works with the same server):
     ```bash
     python3 client.py
     ```
3. In the graphical client, type a username and press **Connect**.
   - Type a message and press **Send** (or Enter) to send it to everyone.
   - To send a private message, double-click a name in **Online users**, or type `/pm <name> <message>`.
   - Press **Disconnect** to leave.
4. In the console client, type `list` to see who is online, `/pm <name> <message>` for a private message, and `quit` to leave.
5. Stop the server with `Ctrl + C` in the server terminal.

## Message Format

Plain-text commands, one per line. The first word is the command and the rest is the data.

| Message | Sent By | Meaning |
|---------|---------|---------|
| `LOGIN <username>` | Client → Server | Join the chat with a username |
| `OK <text>` | Server → Client | Request accepted |
| `ERROR <reason>` | Server → Client | Request rejected |
| `MSG <text>` | Client → Server | Send a public message |
| `MSG <username> <text>` | Server → Client | A message from another user |
| `PM <username> <text>` | Client → Server | Send a private message to one user |
| `PM <sender> <text>` | Server → Client | A private message from another user |
| `LIST` | Client → Server | Ask for online users |
| `USERS <name1,name2,...>` | Server → Client | List of online users |
| `JOINED <username>` | Server → Client | A user joined |
| `LEFT <username>` | Server → Client | A user left |
| `QUIT` | Client → Server | Leave the chat |

## Project Structure

```
simple-chat-system/
├── server.py       # main server, accepts connections, one thread per client
├── client_gui.py   # graphical client (Tkinter)
├── client.py       # console client
└── README.md
```
