  msg_length = conn.recv(HEADER).decode(FORMAT)                   #wait for the msg from client ,
        msg_length = int(msg_length)                            
        msg = conn.recv(msg_length).decode(FORMAT)    