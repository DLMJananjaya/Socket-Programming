import socket
import threading

# List to store connected clients
clients = []
usernames = []

def broadcast(message):
    for client in clients:
        client.send(message)

def handle_client(client):
    while True:
        try:
            message = client.recv(1024)
            broadcast(message)
        except:
            # If client leaves
            index = clients.index(client)
            clients.remove(client)
            left_user = usernames[index]
            usernames.remove(left_user)

            broadcast(f"{left_user} left the chat\n".encode())
            client.close()
            break

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("", 5000))   # listen on port 5000
    server.listen()

    print("Server started... waiting for clients")

    while True:
        client, address = server.accept()
        print(f"Connected with {address}")

        client.send("USERNAME".encode())
        username = client.recv(1024).decode()

        usernames.append(username)
        clients.append(client)

        print(f"{username} joined.")
        broadcast(f"{username} joined the chat\n".encode())

        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

if __name__ == "_main_":
    main()