import socket
import threading
import queue
import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime

HOST = "127.0.0.1"
PORT = 65432

events = queue.Queue()   # the network thread puts events here, the GUI thread reads them
sock = None              # the connection to the server (None when offline)
username = None          # our username once the server accepts the login


#Returns the current time as HH:MM, shown next to each chat message
def current_time():
    return datetime.now().strftime("%H:%M")


# ---------------- NETWORK THREAD (may block, never touches the window) ----------------

#Connects to the server, logs in, then puts every line it receives into the queue
def network_worker(name):
    try:
        s = socket.create_connection((HOST, PORT), timeout=5)
        s.settimeout(None)
    except OSError as e:
        events.put(("error", f"Could not connect to the server: {e}"))
        return

    events.put(("connected", s))
    s.sendall(f"LOGIN {name}\n".encode())
    try:
        for line in s.makefile("r"):          # waits for each full line from the server
            events.put(("line", line.rstrip("\n")))
    except OSError:
        pass
    events.put(("closed", None))


# ---------------- GUI THREAD (the only thread that changes widgets) ----------------

#Adds one line to the chat box, in a colour if a tag is given
def show(text, tag=None):
    chat_box.config(state="normal")
    chat_box.insert(tk.END, text + "\n", tag)
    chat_box.see(tk.END)
    chat_box.config(state="disabled")


#Sends one command line to the server
def send_line(text):
    if sock is None:
        return
    try:
        sock.sendall((text + "\n").encode())
    except OSError:
        show("Connection lost.", "error")


#Enables or disables buttons depending on whether we are logged in
def set_online(online):
    login_state = "disabled" if online else "normal"
    chat_state = "normal" if online else "disabled"
    name_entry.config(state=login_state)
    connect_button.config(state=login_state)
    disconnect_button.config(state=chat_state)
    message_entry.config(state=chat_state)
    send_button.config(state=chat_state)


#Connect button: start the network thread, or retry LOGIN if the name was rejected
def connect():
    name = name_entry.get().strip()
    if not name:
        show("Please enter a username.", "error")
        return
    if sock is None:
        status_label.config(text="Connecting...", fg="orange")
        threading.Thread(target=network_worker, args=(name,), daemon=True).start()
    else:
        send_line(f"LOGIN {name}")


#Disconnect button: tell the server we are leaving
def disconnect():
    send_line("QUIT")


#Send button / Enter key: send a public message, or a private one with /pm
def send_chat(event=None):
    text = message_entry.get().strip()
    if not text or username is None:
        return
    if text.startswith("/pm "):
        parts = text[4:].split(" ", 1)
        if len(parts) < 2:
            show("Use: /pm <name> <message>", "error")
            return
        send_line(f"PM {parts[0]} {parts[1]}")
        show(f"[{current_time()}] (private to {parts[0]}) You: {parts[1]}", "private")
    else:
        send_line(f"MSG {text}")
        show(f"[{current_time()}] You: {text}", "me")
    message_entry.delete(0, tk.END)


#Double-clicking a name in the online list starts a private message to them
def start_private(event):
    selection = users_list.curselection()
    if selection:
        message_entry.delete(0, tk.END)
        message_entry.insert(0, f"/pm {users_list.get(selection[0])} ")
        message_entry.focus()


#Handles one line from the server (same message format as the console client)
def handle_line(line):
    global username
    section = line.split(" ", 1)
    command = section[0]
    data = section[1] if len(section) > 1 else ""

    if command == "OK":
        if username is None and data.startswith("Welcome "):
            username = data[len("Welcome "):]
            status_label.config(text=f"Online as {username}", fg="green")
            set_online(True)
            send_line("LIST")
        show(f"[Server]: {data}", "info")
    elif command == "ERROR":
        show(f"[Error]: {data}", "error")
        if username is None:
            status_label.config(text="Not logged in", fg="red")
    elif command == "MSG":
        sender, text = data.split(" ", 1)
        show(f"[{current_time()}] {sender}: {text}")
    elif command == "PM":
        sender, text = data.split(" ", 1)
        show(f"[{current_time()}] (private) {sender}: {text}", "private")
    elif command == "USERS":
        users_list.delete(0, tk.END)
        for name in data.split(","):
            if name:
                users_list.insert(tk.END, name)
    elif command in ("JOINED", "LEFT"):
        show(f"* {data} has {'joined' if command == 'JOINED' else 'left'} the chat", "info")
        send_line("LIST")          # refresh the online list
    else:
        show(line)


#Runs every 100 ms in the GUI thread and handles everything the network thread queued
def poll_events():
    global sock, username
    while not events.empty():
        kind, data = events.get()
        if kind == "connected":
            sock = data
            status_label.config(text="Connected, logging in...", fg="orange")
        elif kind == "line":
            handle_line(data)
        elif kind == "error":
            show(data, "error")
            status_label.config(text="Offline", fg="red")
        elif kind == "closed":
            sock.close()
            sock = None
            username = None
            users_list.delete(0, tk.END)
            set_online(False)
            status_label.config(text="Offline", fg="red")
            show("-- disconnected --", "info")
    root.after(100, poll_events)


#Closing the window: leave the chat properly first
def on_close():
    send_line("QUIT")
    root.destroy()


# ---------------- WINDOW LAYOUT ----------------

root = tk.Tk()
root.title("Simple Chat System")
root.geometry("640x440")

top = tk.Frame(root)
top.pack(fill="x", padx=8, pady=6)
tk.Label(top, text="Username:").pack(side="left")
name_entry = tk.Entry(top, width=18)
name_entry.pack(side="left", padx=4)
name_entry.bind("<Return>", lambda event: connect())
connect_button = tk.Button(top, text="Connect", command=connect)
connect_button.pack(side="left")
disconnect_button = tk.Button(top, text="Disconnect", command=disconnect)
disconnect_button.pack(side="left", padx=4)
status_label = tk.Label(top, text="Offline", fg="red")
status_label.pack(side="right")

bottom = tk.Frame(root)
bottom.pack(side="bottom", fill="x", padx=8, pady=6)
message_entry = tk.Entry(bottom)
message_entry.pack(side="left", fill="x", expand=True)
message_entry.bind("<Return>", send_chat)
send_button = tk.Button(bottom, text="Send", command=send_chat)
send_button.pack(side="left", padx=4)
tk.Label(root, text="Private message: double-click a name, or type /pm <name> <message>",
         fg="gray").pack(side="bottom")

middle = tk.Frame(root)
middle.pack(fill="both", expand=True, padx=8)
side = tk.Frame(middle)
side.pack(side="right", fill="y", padx=(8, 0))
tk.Label(side, text="Online users").pack()
users_list = tk.Listbox(side, width=18)
users_list.pack(fill="y", expand=True)
users_list.bind("<Double-Button-1>", start_private)

chat_box = scrolledtext.ScrolledText(middle, state="disabled", wrap="word", width=40, height=10)
chat_box.pack(side="left", fill="both", expand=True)
chat_box.tag_config("error", foreground="red")
chat_box.tag_config("private", foreground="purple")
chat_box.tag_config("info", foreground="gray")
chat_box.tag_config("me", foreground="blue")

set_online(False)
root.protocol("WM_DELETE_WINDOW", on_close)
root.after(100, poll_events)
root.mainloop()
