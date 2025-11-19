import socket

HEADER = 64
PORT = 10000
FORMAT = 'utf-8'
DISCONNECT_MESSAGE = "!DISCONNECT"
SERVER = "10.1.102.145"
ADDR = (SERVER, PORT)
# print(socket.gethostbyname(socket.gethostname()))

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(ADDR)

def send(msg):
    message = msg.encode(FORMAT)                            #msg = "hello" ,after encode become b'hello'
    msg_length = len(message)
    send_length = str(msg_length).encode(FORMAT)            #convert 5 to "5" ,then b'5'
    send_length += b' ' * (HEADER - len(send_length))
    client.send(send_length)
    client.send(message)
send("Hello world!")
send("Hello world!")
send("Hello world!")