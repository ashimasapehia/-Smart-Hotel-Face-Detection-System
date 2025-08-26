import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import os
import json
from datetime import datetime

GUEST_DATA_FILE = "guest_data.json"
KNOWN_FACES_DIR = "known_faces"

if not os.path.exists(KNOWN_FACES_DIR):
    os.makedirs(KNOWN_FACES_DIR)

rooms = {
    100: {"ac": True, "price": 2000, "booked": False},
    101: {"ac": False, "price": 1500, "booked": False},
    102: {"ac": True, "price": 2200, "booked": False},
    103: {"ac": False, "price": 1400, "booked": False},
    104: {"ac": True, "price": 2500, "booked": False},
    105: {"ac": False, "price": 1600, "booked": False},
    106: {"ac": True, "price": 2300, "booked": False},
    107: {"ac": False, "price": 1350, "booked": False},
    108: {"ac": True, "price": 2100, "booked": False},
    109: {"ac": False, "price": 1450, "booked": False},
    110: {"ac": True, "price": 2400, "booked": False}
}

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

def show_guest_interface(name, image_path, room):
    win = tk.Toplevel()
    win.title("Guest Info")
    win.geometry("400x300")
    tk.Label(win, text=f"Welcome back, {name}!", font=("Arial", 18)).pack(pady=10)
    tk.Label(win, text=f"Room Number: {room}", font=("Arial", 14)).pack(pady=5)
    tk.Label(win, text="Enjoy your stay!", font=("Arial", 14)).pack(pady=10)
    tk.Button(win, text="Close", command=win.destroy).pack(pady=10)
    win.mainloop()

def show_new_guest_interface(guest_image_path):
    def ask_guest_name(room_no):
        name_window = tk.Toplevel(root)
        name_window.title("Enter Guest Name")
        name_window.geometry("300x150")
        tk.Label(name_window, text="Please enter your name:").pack(pady=10)
        name_entry = tk.Entry(name_window)
        name_entry.pack(pady=5)

        def confirm_name():
            entered_name = name_entry.get().strip()
            if not entered_name:
                messagebox.showwarning("Invalid", "Name cannot be empty.")
                return
            book_room(room_no, entered_name)
            name_window.destroy()

        tk.Button(name_window, text="Confirm", command=confirm_name).pack(pady=10)

    def book_room(room_no, guest_name):
        if rooms[room_no]["booked"]:
            messagebox.showinfo("Room Booked", f"Room {room_no} is already booked.")
        else:
            rooms[room_no]["booked"] = True
            data = load_guest_data()
            data[guest_name] = {
                "room": room_no,
                "check_in": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            save_guest_data(data)
            os.rename(guest_image_path, os.path.join(KNOWN_FACES_DIR, f"{guest_name}.jpg"))
            messagebox.showinfo("Success", f"Room {room_no} booked successfully for {guest_name}!")
            root.destroy()

    root = tk.Toplevel()
    root.title("New Guest - Choose a Room")
    root.geometry("600x600")

    tk.Label(root, text="Select Your Room", font=("Arial", 20)).pack(pady=10)
    frame = tk.Frame(root)
    frame.pack()

    for idx, (room_no, info) in enumerate(rooms.items()):
        status = "Booked" if info["booked"] else "Available"
        btn = tk.Button(
            frame,
            text=f"Room {room_no}\n{'AC' if info['ac'] else 'Non-AC'}\n₹{info['price']}\n{status}",
            width=18,
            height=5,
            bg="lightgreen" if not info["booked"] else "gray",
            state="normal" if not info["booked"] else "disabled",
            command=lambda r=room_no: ask_guest_name(r)
        )
        btn.grid(padx=10, pady=10, row=idx//3, column=idx%3)

    root.mainloop()

def open_camera_window():
    global cap, video_label

    cam_window = tk.Toplevel()
    cam_window.title("Camera Feed")
    cam_window.geometry("800x600")

    video_label = tk.Label(cam_window)
    video_label.pack()

    cap = cv2.VideoCapture(0)

    def update_frame():
        ret, frame = cap.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # FIX BLUE TINT
            frame = cv2.convertScaleAbs(frame, alpha=1.1, beta=15)
            b, g, r = cv2.split(frame)
            r = cv2.add(r, 15)
            b = cv2.subtract(b, 15)
            frame = cv2.merge((b, g, r))

            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(image=img)
            video_label.imgtk = imgtk
            video_label.configure(image=imgtk)

        video_label.after(10, update_frame)

    update_frame()

    def on_close():
        cap.release()
        cam_window.destroy()

    cam_window.protocol("WM_DELETE_WINDOW", on_close)
    cam_window.mainloop()
