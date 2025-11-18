import socket
import threading

PORT = 10000

SERVER = socket.gethostbyname(socket.gethostname())  #get the IP of host

ADDR = (SERVER, PORT)

server = socket.socket(socket.AF_INET,socket.SOCK_STREAM)     #Create a ipv4 TCP socket 
server.bind(ADDR)       #connect host ip and port number

