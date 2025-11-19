import socket
import threading

username = input("Enter username: ")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('16.16.187.24', 5000))

def receive():
    while True:
        try:
            msg = client.recv(1024).decode()

            if msg == "USERNAME":
                client.send(username.encode())
            else:
                print(msg)
        except:
            print("Error occurred")
            client.close()
            break

def write():
    while True:
        message = f"{username}: {input('')}"
        client.send(message.encode())

receive_thread = threading.Thread(target=receive)
receive_thread.start()

write_thread = threading.Thread(target=write)
write_thread.start()