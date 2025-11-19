import socket
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox
import datetime

HOST = '16.16.187.24'
PORT = 5000

LOGIN_BG = "#F0F2F5"
LOGIN_CARD = "#FFFFFF"
LOGIN_BTN = "#008069"
LOGIN_TEXT = "#41525D"

COLOR_HEADER = "#008069"
COLOR_BG = "#EFE7DE"
COLOR_ME = "#D9FDD3"
COLOR_OTHER = "#FFFFFF"
COLOR_INPUT_CONTAINER = "#F0F2F5"
COLOR_INPUT_PILL = "#FFFFFF"

class WhatsAppGUI:
    def __init__(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.username = ""
        self.running = False

        self.root = tk.Tk()
        self.root.title("Sign In")
        self.root.geometry("450x600")
        self.root.configure(bg=LOGIN_BG)

        self.build_login_screen()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()

    def build_login_screen(self):
        self.login_frame = tk.Frame(self.root, bg=LOGIN_BG)
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(self.login_frame, bg=LOGIN_CARD, padx=40, pady=40)
        card.pack(ipadx=10, ipady=10)

        lbl_logo = tk.Label(card, text="Whats up!", font=("Helvetica", 30, "bold"), fg=LOGIN_BTN, bg=LOGIN_CARD)
        lbl_logo.pack(pady=(0, 10))

        lbl_sub = tk.Label(card, text="Enter your name to join", font=("Arial", 11), fg="#5f6368", bg=LOGIN_CARD)
        lbl_sub.pack(pady=(5, 20))

        self.entry_user = tk.Entry(card, font=("Arial", 12), width=25, bd=1, relief="solid")
        self.entry_user.pack(ipady=5, pady=(0, 20))
        self.entry_user.bind("<Return>", self.attempt_login)

        self.lbl_error = tk.Label(card, text="", font=("Arial", 9), fg="#d93025", bg=LOGIN_CARD)
        self.lbl_error.pack(pady=(0, 10))

        btn_next = tk.Button(card, text="START CHAT", font=("Arial", 10, "bold"), bg=LOGIN_BTN, fg="white", 
                             bd=0, padx=20, pady=10, command=self.attempt_login, cursor="hand2")
        btn_next.pack(fill=tk.X)

    def attempt_login(self, event=None):
        user = self.entry_user.get().strip()
        if not user:
            self.lbl_error.config(text="Enter a name")
            return
        self.username = user
        try:
            self.client.connect((HOST, PORT))
            self.login_frame.destroy()
            self.build_chat_screen()
            self.running = True
            threading.Thread(target=self.receive_msg, daemon=True).start()
        except Exception as e:
            self.lbl_error.config(text=f"Connection Failed.\nCheck Server IP.")
            print(e)

    def build_chat_screen(self):
        self.root.title("Group Chat")
        self.root.geometry("420x700")
        self.root.configure(bg=COLOR_BG)

        header_frame = tk.Frame(self.root, bg=COLOR_HEADER, height=60)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)

        icon_canvas = tk.Canvas(header_frame, width=40, height=40, bg=COLOR_HEADER, highlightthickness=0)
        icon_canvas.pack(side=tk.LEFT, padx=15)
        icon_canvas.create_oval(5, 5, 35, 35, fill="white", outline="")
        icon_canvas.create_text(20, 20, text=":)", fill=COLOR_HEADER, font=("Arial", 14, "bold"))

        lbl_title = tk.Label(header_frame, text="Chat Group", bg=COLOR_HEADER, fg="white", font=("Helvetica", 14, "bold"))
        lbl_title.pack(side=tk.LEFT, pady=5)

        self.canvas = tk.Canvas(self.root, bg=COLOR_BG, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.root, command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLOR_BG)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=400)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.canvas.bind('<Configure>', self._on_canvas_configure)

        input_container = tk.Frame(self.root, bg=COLOR_INPUT_CONTAINER, pady=10, padx=10)
        input_container.pack(side=tk.BOTTOM, fill=tk.X)

        # --- FIX: Pack Button FIRST (Right) ---
        # This ensures the button always claims its space, even if window is small
        btn_send = tk.Button(input_container, text="➤", font=("Arial", 14), bg=COLOR_HEADER, fg="white", 
                             bd=0, command=self.send_msg, activebackground="#054c44", activeforeground="white",
                             width=3)
        btn_send.pack(side=tk.RIGHT, padx=(10, 0))

        # --- THEN Pack the Input (Left & Expand) ---
        self.input_canvas = tk.Canvas(input_container, height=50, bg=COLOR_INPUT_CONTAINER, highlightthickness=0)
        self.input_canvas.pack(fill=tk.X, expand=True, side=tk.LEFT)
        self.input_canvas.bind('<Configure>', self.draw_input_pill)

        self.entry_msg = tk.Entry(self.root, font=("Helvetica", 12), bd=0, bg=COLOR_INPUT_PILL, relief=tk.FLAT)
        self.entry_window = self.input_canvas.create_window(20, 25, window=self.entry_msg, anchor="w", width=250)
        self.entry_msg.bind("<Return>", self.send_msg)

    def draw_input_pill(self, event):
        self.input_canvas.delete("pill")
        width = event.width
        height = event.height
        self.draw_rounded_rect(self.input_canvas, 0, 5, width, height-5, 20, COLOR_INPUT_PILL, tag="pill")
        self.input_canvas.tag_lower("pill")
        self.input_canvas.itemconfigure(self.entry_window, width=width-40)

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas.find_withtag("all")[0], width=event.width)

    def receive_msg(self):
        while self.running:
            try:
                msg = self.client.recv(1024).decode('utf-8')
                if msg == 'USERNAME':
                    self.client.send(self.username.encode('utf-8'))
                else:
                    self.display_bubble(msg)
            except:
                self.client.close()
                break

    def send_msg(self, event=None):
        msg = self.entry_msg.get()
        if msg.strip():
            full_msg = f"{self.username}: {msg}"
            try:
                self.client.send(full_msg.encode('utf-8'))
                self.entry_msg.delete(0, tk.END)
            except:
                self.on_close()

    def display_bubble(self, message_text):
        is_me = message_text.startswith(f"{self.username}:")
        
        if is_me:
            display_text = message_text.split(": ", 1)[1]
            bg_color = COLOR_ME
            anchor = "e"
        else:
            display_text = message_text
            bg_color = COLOR_OTHER
            anchor = "w"

        row_frame = tk.Frame(self.scrollable_frame, bg=COLOR_BG)
        row_frame.pack(fill=tk.X, pady=4, padx=15)

        temp_font = ("Helvetica", 11)
        dummy_canvas = tk.Canvas(self.root)
        text_id = dummy_canvas.create_text(0, 0, text=display_text, font=temp_font, width=260)
        bbox = dummy_canvas.bbox(text_id)
        text_width = bbox[2] - bbox[0] + 25
        text_height = bbox[3] - bbox[1] + 35 

        bubble_canvas = tk.Canvas(row_frame, width=text_width + 5, height=text_height + 5, 
                                  bg=COLOR_BG, highlightthickness=0)
        bubble_canvas.pack(side=tk.RIGHT if is_me else tk.LEFT)

        self.draw_rounded_rect(bubble_canvas, 2, 2, text_width, text_height, 18, bg_color)

        bubble_canvas.create_text(14, 12, text=display_text, font=temp_font, anchor="nw", width=260, fill="#111b21")
        
        time_str = datetime.datetime.now().strftime("%H:%M")
        bubble_canvas.create_text(text_width - 10, text_height - 8, text=time_str, font=("Arial", 8), fill="gray", anchor="se")

        self.root.after(10, lambda: self.canvas.yview_moveto(1.0))

    def draw_rounded_rect(self, canvas, x1, y1, x2, y2, radius, color, tag=None):
        points = [x1+radius, y1,
                  x1+radius, y1,
                  x2-radius, y1,
                  x2-radius, y1,
                  x2, y1,
                  x2, y1+radius,
                  x2, y1+radius,
                  x2, y2-radius,
                  x2, y2-radius,
                  x2, y2,
                  x2-radius, y2,
                  x2-radius, y2,
                  x1+radius, y2,
                  x1+radius, y2,
                  x1, y2,
                  x1, y2-radius,
                  x1, y2-radius,
                  x1, y1+radius,
                  x1, y1+radius,
                  x1, y1]
        return canvas.create_polygon(points, smooth=True, fill=color, tags=tag)

    def on_close(self):
        self.running = False
        try:
            self.client.close()
        except:
            pass
        self.root.destroy()
        exit()

if __name__ == "__main__":
    WhatsAppGUI()