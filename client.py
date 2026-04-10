import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, simpledialog
import queue

class ChatClient:
    def __init__(self, master):
        self.master = master
        self.master.title("Chat Client")

        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client.connect(("127.0.0.1", 5000))

        self.name = simpledialog.askstring("Name", "Enter your name:", parent=master)
        self.client.send(self.name.encode())

        self.queue = queue.Queue()

        # Chat display
        self.chat_area = scrolledtext.ScrolledText(master, state='disabled', wrap=tk.WORD)
        self.chat_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # Input area
        self.entry = tk.Text(master, height=2)
        self.entry.pack(padx=10, pady=(0, 10), fill=tk.X)

        # Send button
        self.send_button = tk.Button(master, text="Send", command=self.send_message)
        self.send_button.pack(pady=(0, 10))

        # Threads
        self.running = True
        threading.Thread(target=self.receive_messages, daemon=True).start()

        self.update_gui()

        self.master.protocol("WM_DELETE_WINDOW", self.close)

    def send_message(self):
        message = self.entry.get("1.0", tk.END).strip()
        if message:
            full_message = f"{self.name}: {message}"
            self.client.send(full_message.encode())
            self.entry.delete("1.0", tk.END)

    def receive_messages(self):
        while self.running:
            try:
                message = self.client.recv(1024).decode()
                if not message:
                    break
                self.queue.put(message)
            except:
                break

        self.queue.put("Server disconnected. Closing client...")
        self.running = False

    def update_gui(self):
        try:
            while True:
                message = self.queue.get_nowait()
                self.chat_area.config(state='normal')
                self.chat_area.insert(tk.END, message + "\n")
                self.chat_area.yview(tk.END)
                self.chat_area.config(state='disabled')
        except queue.Empty:
            pass

        if self.running:
            self.master.after(100, self.update_gui)

        if not self.running:
            self.master.after(1000, self.master.destroy)
            return

    def close(self):
        self.running = False
        try:
            self.client.close()
        except:
            pass
        self.master.destroy()

root = tk.Tk()
app = ChatClient(root)
root.mainloop()