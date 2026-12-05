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
├── server.py   # main server, accepts connections, one thread per client
├── client.py   # client program
└── README.md
```
