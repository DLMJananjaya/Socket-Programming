import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, simpledialog, messagebox

# GUI SETUP FIRST

root = tk.Tk()
root.title("Chat Client")

chat_window = scrolledtext.ScrolledText(root, width=50, height=20)
chat_window.pack(padx=10, pady=10)
chat_window.config(state="disabled")

msg_entry = tk.Entry(root, width=40)
msg_entry.pack(side="left", padx=10, pady=10)

def send_message():
    message = msg_entry.get().strip()
    msg_entry.delete(0, tk.END)

    if message != "":
        text = f"{username}: {message}"
        try:
            client.send(text.encode())
        except:
            messagebox.showerror("Error", "Connection lost")
            root.quit()

send_button = tk.Button(root, text="Send", command=send_message)
send_button.pack(side="left", padx=5)


# NETWORK SETUP

username = simpledialog.askstring("Username", "Enter your username:")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    client.connect(('16.16.187.24', 5000))
except Exception as e:
    messagebox.showerror("Connection Error", str(e))
    root.destroy()

# THREAD FUNCTIONS

def receive():
    while True:
        try:
            msg = client.recv(1024).decode()

            if msg == "USERNAME":
                client.send(username.encode())
            else:
                chat_window.config(state="normal")
                chat_window.insert(tk.END, msg + "\n")
                chat_window.yview(tk.END)
                chat_window.config(state="disabled")

        except:
            chat_window.config(state="normal")
            chat_window.insert(tk.END, "⚠️ Connection lost.\n")
            chat_window.config(state="disabled")
            client.close()
            break


# START THREADS

receive_thread = threading.Thread(target=receive, daemon=True)
receive_thread.start()

root.mainloop()
