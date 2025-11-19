import socket                               #import the related module
import threading

HEADER = 64
PORT = 10000
SERVER = socket.gethostbyname(socket.gethostname())             #get the IP of host
ADDR = (SERVER, PORT)
FORMAT = 'utf-8'
DISCONNECT_MESSAGE = "!DISCONNECT"

server = socket.socket(socket.AF_INET,socket.SOCK_STREAM)     #Create a ipv4 TCP socket 
server.bind(ADDR)                                             #connect host ip and port number

def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected.")

    connected = True
    while connected:
        msg_length = conn.recv(HEADER).decode(FORMAT)                   #wait for the msg from client ,
        msg_length = int(msg_length)                            
        msg = conn.recv(msg_length).decode(FORMAT)                      
        if msg == DISCONNECT_MESSAGE:                                   
            connected = False
        
        print(f"[{addr}] {msg}")
        conn.send("Message Recieved".encode(FORMAT))                    #reply from the server
        
    conn.close()                                                        #done with the client and free up resources

def start():                                                            #defining start
    server.listen()
    print(f"[LISTENING] Server is listening on {SERVER}")
    while True:
        conn, addr = server.accept()                                    #get the connection and address(ip +port)
        thread = threading.Thread(target=handle_client, args=(conn, addr))         #create new thread
        thread.start()                                                  #this start() is not same we created
        
        print(f"[ACTIVE CONNECTIONS] {threading.active_count()-1}")

print("[STARTING] Server is starting...")
start()                                                                 #calling function
