import socket
import threading
from customtkinter import *

class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry("400x300")
        self.title("Chat")
        self.username = "Artem"

        # ===== MENU =====
        self.menu = CTkFrame(self, width=40)
        self.menu.pack(side="left", fill="y")
        self.menu.pack_propagate(False)

        self.menu_open = False
        self.toggle_btn = CTkButton(self.menu, text="▶️", width=30, command=self.toggle_menu)
        self.toggle_btn.pack(pady=5)

        self.name_entry = CTkEntry(self.menu, width=160, placeholder_text="Імʼя")
        self.name_entry.bind("<Return>", self.change_username)

        # ===== CHAT =====
        self.chat = CTkTextbox(self, state="disabled")
        self.chat.pack(expand=True, fill="both")

        bottom = CTkFrame(self, height=40)
        bottom.pack(fill="x")

        self.entry = CTkEntry(bottom, placeholder_text="Введіть повідомлення")
        self.entry.pack(side="left", expand=True, fill="x", padx=5)

        CTkButton(bottom, text=">", width=40, command=self.send_message).pack(side="right", padx=5)

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # ===== NETWORK =====
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.sock.connect(("localhost", 8000))
            self.sock.sendall(f"TEXT@SYSTEM@{self.username} joined\n".encode())
            threading.Thread(target=self.recv_loop, daemon=True).start()
        except Exception as e:
            self.add_message(f"[SYSTEM] {e}")

    # ===== MENU =====
    def toggle_menu(self):
        self.menu_open = not self.menu_open
        self.menu.configure(width=200 if self.menu_open else 40)
        self.toggle_btn.configure(text="◀️" if self.menu_open else "▶️")

        if self.menu_open:
            self.name_entry.pack(pady=10)
            self.name_entry.focus()
        else:
            self.name_entry.pack_forget()

    def change_username(self, event=None):
        new = self.name_entry.get().strip()
        if not new:
            return
        old = self.username
        self.username = new
        self.name_entry.delete(0, "end")
        self.add_message(f"[SYSTEM] {old} → {self.username}")

    # ===== CHAT =====
    def add_message(self, text):
        self.after(0, self._add_message_ui, text)

    def _add_message_ui(self, text):
        self.chat.configure(state="normal")
        self.chat.insert("end", text + "\n")
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def send_message(self):
        msg = self.entry.get().strip()
        if not msg:
            return
        self.entry.delete(0, "end")
        self.add_message(f"{self.username}: {msg}")
        try:
            self.sock.sendall(f"TEXT@{self.username}@{msg}\n".encode())
        except:
            pass

    # ===== SOCKET =====
    def recv_loop(self):
        buffer = ""
        while True:
            try:
                data = self.sock.recv(4096)
                if not data:
                    break
                buffer += data.decode()
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except:
                break

    def handle_line(self, line):
        parts = line.split("@", 2)
        if len(parts) == 3 and parts[0] == "TEXT":
            self.add_message(f"{parts[1]}: {parts[2]}")

    def on_close(self):
        try:
            self.sock.close()
        except:
            pass
        self.destroy()


MainWindow().mainloop()