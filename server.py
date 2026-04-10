import socket
import threading

clients = []
names = []

def broadcast(message, sender_socket):
    for client in clients:
        try:
            if client == sender_socket:
                decoded = message.decode()
                msg_only = decoded.split(": ", 1)[1] if ": " in decoded else decoded
                client.send(msg_only.encode())
            else:
                client.send(message)
        except:
            remove_client(client)

def remove_client(client):
    if client in clients:
        index = clients.index(client)
        name = names[index]

        print(f"{name} disconnected")

        clients.remove(client)
        names.remove(name)
        client.close()

def handle_client(client):
    try:
        name = client.recv(1024).decode()
        names.append(name)
        clients.append(client)

        print(f"{name} connected")

        broadcast(f"{name} has joined the chat!".encode(), client)

        while True:
            message = client.recv(1024)
            if not message:
                break
            broadcast(message, client)

    except:
        pass
    finally:
        remove_client(client)

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("0.0.0.0", 5000))
    server.listen()

    print("Server running on port 5000...")

    while True:
        client, addr = server.accept()
        print(f"Connection from {addr}")

        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

start_server()