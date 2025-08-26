import tkinter as tk
from tkinter import messagebox
import json
import os

GUEST_DATA_FILE = "guest_data.json"

def load_guest_data():
    if os.path.exists(GUEST_DATA_FILE):
        with open(GUEST_DATA_FILE, "r") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}

def save_guest_data(data):
    with open(GUEST_DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def launch_admin_panel():
    data = load_guest_data()

    win = tk.Toplevel()
    win.title("Admin Panel")
    win.geometry("500x400")

    listbox = tk.Listbox(win, width=60, height=15)
    listbox.pack()

    for guest, info in data.items():
        if isinstance(info, dict):
            room = info.get("room", "N/A")
            time = info.get("check_in", "N/A")
        else:
            room = "N/A"
            time = "N/A"
        listbox.insert(tk.END, f"{guest} - Room {room} - Checked in: {time}")

    def delete_booking():
        selection = listbox.curselection()
        if not selection:
            messagebox.showwarning("Select Guest", "Please select a booking to delete.")
            return
        guest_name = listbox.get(selection[0]).split(" - ")[0]
        if guest_name in data:
            del data[guest_name]
            save_guest_data(data)
            listbox.delete(selection[0])
            messagebox.showinfo("Deleted", f"Booking for {guest_name} deleted.")

    tk.Button(win, text="Delete Booking", command=delete_booking).pack(pady=5)
