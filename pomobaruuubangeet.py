import tkinter as tk
from tkinter import messagebox, filedialog
import json
import os
import hashlib
import time
from datetime import datetime
import winsound

# --- FOLDER & FILE DATA ---
data_folder = "c:\\AURELLIA\\SEM 1\\PEMDAS\\pomodoroow"
data_file = os.path.join(data_folder, "pomodoro_data.json")

if not os.path.exists(data_folder):
    os.makedirs(data_folder)

# --- GLOBAL VAR ---
saved_data = {}
tasks = []
deleted_tasks = []
pomodoro_count = 0
completed_pomodoro = []

# --- LOAD DATA ---
if os.path.exists(data_file):
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)
        tasks = saved_data.get("tasks", [])
        deleted_tasks = saved_data.get("deleted_tasks", [])
        pomodoro_count = saved_data.get("pomodoro_count", 0)
        completed_pomodoro = saved_data.get("completed_pomodoro", [])
    except json.JSONDecodeError:
        print("File JSON rusak. Menggunakan data kosong.")

# --- FUNGSI SAVE DATA ---
def save_data():
    global saved_data, tasks, deleted_tasks, pomodoro_count, completed_pomodoro
    saved_data.update({
        "tasks": tasks,
        "deleted_tasks": deleted_tasks,
        "pomodoro_count": pomodoro_count,
        "completed_pomodoro": completed_pomodoro
    })
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(saved_data, f, indent=4, ensure_ascii=False)

# --- FUNGSI HASH PASSWORD ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- CREATE BUTTON CUTE ---
def create_cute_button(parent, text, command, bg_color, emoji):
    btn = tk.Button(parent, text=f"{emoji} {text}", command=command, font=("Comic Sans MS", 7, "bold"),
                    bg=bg_color, fg="white", bd=0, padx=8, pady=4, activebackground=bg_color, cursor="hand2")
    return btn

# --- LOGIN / REGISTRASI GUI ---
def ask_username_and_password():
    global saved_data
    login_win = tk.Tk()
    login_win.title("✨ Login / Registrasi Pomodoro ✨")
    login_win.geometry("350x250")
    login_win.configure(bg="#FFE5EC")
    login_win.resizable(False, False)

    tk.Label(login_win, text="🍓 Selamat datang, Bestie! 🍓",
             font=("Comic Sans MS", 12, "bold"), bg="#FFE5EC", fg="#FF1493").pack(pady=(10,5))
    tk.Label(login_win, text="Masukkan username:", font=("Comic Sans MS", 9), bg="#FFE5EC", fg="#FF69B4").pack(pady=(0,2))
    username_var = tk.StringVar()
    username_entry = tk.Entry(login_win, font=("Comic Sans MS", 10), bg="white", fg="#FF1493",
                              bd=2, relief="solid", textvariable=username_var, justify="center")
    username_entry.pack(pady=2)
    username_entry.focus_set()

    tk.Label(login_win, text="Masukkan password (angka):", font=("Comic Sans MS", 9), bg="#FFE5EC", fg="#FF69B4").pack(pady=(5,2))
    password_var = tk.StringVar()
    password_entry = tk.Entry(login_win, font=("Comic Sans MS", 10), bg="white", fg="#FF1493",
                              bd=2, relief="solid", textvariable=password_var, justify="center", show="*")
    password_entry.pack(pady=2)

    error_label = tk.Label(login_win, text="", font=("Comic Sans MS", 8), bg="#FFE5EC", fg="red")
    error_label.pack(pady=(5,2))

    def submit():
        name = username_var.get().strip()
        password = password_var.get().strip()

        if not name or not password:
            error_label.config(text="Username & Password wajib diisi! 🙈💕")
            return
        if not password.isdigit():
            error_label.config(text="Password harus angka! 🔢")
            return

        if name in saved_data:
            stored_hash = saved_data[name].get("password", "")
            if hash_password(password) != stored_hash:
                error_label.config(text="Password salah! 😱")
                return
            else:
                login_win.destroy()
                login_win.username = name
        else:
            # Jika username tidak ada, tawarkan registrasi
            result = messagebox.askyesno("Registrasi 💖", f"Username '{name}' tidak ditemukan.\nApakah mau registrasi baru?")
            if result:
                saved_data[name] = {"password": hash_password(password)}
                save_data()
                messagebox.showinfo("Berhasil! 🎉", f"Username '{name}' berhasil diregistrasi.")
                login_win.destroy()
                login_win.username = name
            else:
                error_label.config(text="Login dibatalkan ❌")
                return

    submit_btn = tk.Button(login_win, text="✨ Masuk / Daftar ✨", font=("Comic Sans MS", 9, "bold"),
                           bg="#FF1493", fg="white", bd=0, padx=10, pady=5,
                           cursor="hand2", activebackground="#C71585", command=submit)
    submit_btn.pack(pady=(10,5))

    login_win.bind('<Return>', lambda e: submit())
    login_win.mainloop()

    return getattr(login_win, 'username', None)

# --- AMBIL USERNAME ---
username = ask_username_and_password()
print("Logged in as:", username)

# --- POMODORO TIMER ---
class PomodoroTimer:
    def __init__(self, master):
        self.master = master
        self.time_left = 0
        self.running = False
        self.paused = False
        self.original_duration = 25 * 60

    def play_sound(self):
        try:
            for _ in range(2):
                winsound.Beep(1000, 300)
                winsound.Beep(1500, 300)
        except:
            print("Beep tidak bisa diputar di sistem ini.")

    def start_timer(self, minutes, seconds=0):
        if self.running and not self.paused:
            return
        if not self.paused:
            self.time_left = minutes*60 + seconds
            self.original_duration = self.time_left
        self.running = True
        self.paused = False
        self.update_timer()

    def pause_timer(self):
        if self.running:
            self.paused = True
            self.running = False

    def reset_timer(self):
        self.running = False
        self.paused = False
        self.time_left = 0
        if 'timer_label' in globals():
            timer_label.config(text="00:00")

    def update_timer(self):
        if self.running:
            mins = self.time_left // 60
            secs = self.time_left % 60
            timer_label.config(text=f"{mins:02d}:{secs:02d}")
            if self.time_left > 0:
                self.time_left -= 1
                self.master.after(1000, self.update_timer)
            else:
                self.running = False
                global pomodoro_count, completed_pomodoro
                pomodoro_count += 1
                completed_pomodoro.append({'time': time.strftime('%H:%M:%S'), 'duration': self.original_duration/60})
                pomodoro_counter_label.config(text=f"🍓 Pomodoro Hari Ini: {pomodoro_count} 🍓")
                save_data()
                self.play_sound()
                messagebox.showinfo("✨ Yeay!", "Pomodoro selesai! Good job! 🎀💕")

# --- FUNGSI CEK TASK SEBELUM START ---
def check_tasks_and_start(minutes, seconds=0):
    if not tasks:
        messagebox.showwarning("Oops! 🙈", "Kamu harus punya setidaknya 1 task di To-Do List sebelum mulai timer! 💕")
        return
    pomodoro.start_timer(minutes, seconds)
def update_task_list():
    """Memperbarui tampilan listbox task."""
    if 'task_list' not in globals():
        return
        
    task_list.delete(0, tk.END)
    for i, task in enumerate(tasks):
        if task.startswith("✓"):
            display_text = f"  ✓  {task[2:]}"
            task_list.insert(tk.END, display_text)
            task_list.itemconfig(i, bg="#FFE5EC", fg="#999999")
        else:
            display_text = f"  ○  {task}"
            task_list.insert(tk.END, display_text)
            if i % 2 == 0:
                task_list.itemconfig(i, bg="#FFF5F8")
            else:
                task_list.itemconfig(i, bg="#FFFFFF")

def add_task():
    """Menambahkan tugas dengan tanggal dan waktu saat ini secara otomatis (via input GUI)."""
    global tasks
    task_text = task_entry.get().strip()
    
    if task_text:
        current_date_str = datetime.now().strftime('%d/%m/%Y %H:%M')
        formatted_task = f"[{current_date_str}] {task_text}"
        
        tasks.append(formatted_task)
        update_task_list()
        save_data()
        task_entry.delete(0, tk.END)
    else:
        messagebox.showwarning("Oops! 🙈", "Tulis dulu task-nya ya! 💕")

def load_tasks_from_file():
    """Membuka dialog file, memuat tasks dari file, dan menambahkan tanggal saat ini secara otomatis."""
    global tasks
    
    filepath = filedialog.askopenfilename(
        defaultextension=".txt",
        filetypes=[("Text files", ".txt"), ("All files", ".*")],
        title="Pilih File Teks yang berisi Daftar Tugas"
    )
    
    if not filepath:
        messagebox.showinfo("Batal", "Tidak ada file yang dipilih.")
        return

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            raw_tasks = [line.strip() for line in f if line.strip()]

        if not raw_tasks:
            messagebox.showwarning("Oops! 🙈", "File kosong atau tidak berisi tugas yang valid.")
            return
        
        current_date_str = datetime.now().strftime('%d/%m/%Y %H:%M')
        stamped_tasks = [f"[{current_date_str}] {task}" for task in raw_tasks]
        
        tasks.extend(stamped_tasks)
        
        update_task_list()
        save_data()
        
        messagebox.showinfo("Berhasil! 🎉", f"{len(stamped_tasks)} tugas berhasil ditambahkan dari file dengan tag waktu!")

    except Exception as e:
        messagebox.showerror("Error! 🤯", f"Gagal membaca file:\n{e}")

# --- FUNGSI RECYCLE BIN TASKS ---

def open_recycle_bin():
    """Membuka jendela baru untuk melihat dan memulihkan task yang dihapus."""
    recycle_win = tk.Toplevel(root)
    recycle_win.title("🗑 Tasks yang Dihapus")
    recycle_win.geometry("500x400")
    recycle_win.configure(bg="#FFE5EC")
    
    title_label = tk.Label(recycle_win, text="Tasks yang Sudah Dihapus (Recycle Bin)", 
                           font=("Comic Sans MS", 12, "bold"), bg="#FFE5EC", fg="#FF1493", pady=5)
    title_label.pack()

    list_frame = tk.Frame(recycle_win, bg="#FFF0F5", padx=10, pady=10)
    list_frame.pack(fill="both", expand=True, padx=10, pady=5)

    scrollbar = tk.Scrollbar(list_frame)
    scrollbar.pack(side="right", fill="y")
    
    deleted_list = tk.Listbox(list_frame, font=("Comic Sans MS", 9), bg="white", fg="#999999", 
                              selectbackground="#FFB6D9", selectforeground="#FF1493", bd=2, relief="solid", 
                              highlightthickness=0, yscrollcommand=scrollbar.set)
    deleted_list.pack(side="left", fill="both", expand=True)
    scrollbar.config(command=deleted_list.yview)

    def update_deleted_list():
        deleted_list.delete(0, tk.END)
        if not deleted_tasks:
            deleted_list.insert(tk.END, "Kotak sampah kosong, kamu bersih! ✨")
            deleted_list.itemconfig(0, fg="#FF69B4", bg="#FFF0F5")
            return
            
        for i, task in enumerate(deleted_tasks):
            deleted_list.insert(tk.END, f"  ✘  {task}")
            
    def restore_task():
        selected = deleted_list.curselection()
        if selected:
            index = selected[0]
            if not deleted_tasks: return
            
            task_to_restore = deleted_tasks.pop(index) 
            
            if task_to_restore.startswith("✓ "):
                 task_to_restore = task_to_restore[2:]

            tasks.append(task_to_restore) 
            
            update_task_list()
            update_deleted_list()
            save_data()
            messagebox.showinfo("Pulih! 💖", "Task berhasil dipulihkan ke To-Do List utama!")
        else:
            messagebox.showwarning("Oops! 🙈", "Pilih task yang mau dipulihkan dulu ya!")

    def permanent_delete():
        global deleted_tasks
        result = messagebox.askyesno("Hapus Permanen? 💣", "Yakin ingin menghapus task yang dipilih secara permanen? Tidak bisa dikembalikan! 😱")
        if result:
            selected = deleted_list.curselection()
            if selected:
                index = selected[0]
                deleted_tasks.pop(index)
                update_deleted_list()
                save_data()
            else:
                messagebox.showwarning("Oops! 🙈", "Pilih task yang mau dihapus permanen dulu!")

    button_frame = tk.Frame(recycle_win, bg="#FFE5EC")
    button_frame.pack(pady=(0, 10))

    restore_btn = create_cute_button(button_frame, "Pulihkan Task", restore_task, "#FF1493", "↩")
    restore_btn.pack(side="left", padx=5)
    
    delete_perm_btn = create_cute_button(button_frame, "Hapus Permanen", permanent_delete, "#8B0000", "🔥")
    delete_perm_btn.pack(side="left", padx=5)

    update_deleted_list()
    recycle_win.transient(root)
    recycle_win.grab_set()
    root.wait_window(recycle_win)

# --- FUNGSI LAINNYA ---

def reset_all_data():
    """Mereset semua data pomodoro dan task, lalu menghapus file data."""
    global pomodoro_count, completed_pomodoro, tasks, deleted_tasks 
    
    result = messagebox.askyesno("Reset Data? 🗑", "Yakin ingin menghapus SEMUA data pomodoro, task, dan sampah task hari ini? Ini tidak bisa dikembalikan. 🥺")
    
    if result:
        pomodoro_count = 0
        completed_pomodoro = []
        tasks = []
        deleted_tasks = []
        
        if os.path.exists(data_file):
            try:
                os.remove(data_file)
            except OSError as e:
                print(f"Error menghapus file {data_file}: {e}")
                save_data()
        
        pomodoro_counter_label.config(text=f"🍓 Pomodoro Hari Ini: {pomodoro_count} 🍓")
        update_task_list()
        pomodoro.reset_timer() 
        messagebox.showinfo("Berhasil! 🎉", "Semua data harian berhasil direset! 💖")

def toggle_task():
    selected = task_list.curselection()
    if selected:
        index = selected[0]
        task = tasks[index]
        if task.startswith("✓"):
            tasks[index] = task[2:]
        else:
            tasks[index] = "✓ " + task
        update_task_list()
        save_data()

def delete_task():
    """Memindahkan task yang dipilih ke list deleted_tasks."""
    global tasks, deleted_tasks
    selected = task_list.curselection()
    if selected:
        result = messagebox.askyesno("Hapus Task? 🗑", "Yakin mau hapus task ini? Task akan dipindahkan ke Recycle Bin. 🥺")
        if result:
            index = selected[0]
            deleted_tasks.append(tasks.pop(index)) 
            
            update_task_list()
            save_data()

def clear_completed():
    global tasks
    tasks = [t for t in tasks if not t.startswith("✓")]
    update_task_list()
    save_data()
    messagebox.showinfo("Yeay! 🎉", "Task yang sudah selesai berhasil dihapus! 💖")

def create_cute_button(parent, text, command, bg_color, emoji):
    btn = tk.Button(parent, text=f"{emoji} {text}", command=command, font=("Comic Sans MS", 7, "bold"), bg=bg_color, fg="white", bd=0, padx=8, pady=4, activebackground=bg_color, cursor="hand2", relief="raised", borderwidth=2)
    return btn

def start_custom_timer():
    try:
        minutes = int(minutes_entry.get()) if minutes_entry.get().strip() else 0
        seconds = int(seconds_entry.get()) if seconds_entry.get().strip() else 0
        
        if minutes == 0 and seconds == 0:
            messagebox.showwarning("Oops! 🙈", "Minimal isi salah satu ya! 💕")
        elif seconds >= 60:
            messagebox.showwarning("Oops! 🙈", "Detik maksimal 59 ya! 💕")
        elif minutes < 0 or seconds < 0:
            messagebox.showwarning("Oops! 🙈", "Harus angka positif ya! 💕")
        else:
            # Panggil fungsi cek tasks
            check_tasks_and_start(minutes, seconds)
            
            # Hanya hapus input jika timer berhasil dimulai
            if pomodoro.running or pomodoro.paused:
                minutes_entry.delete(0, tk.END)
                seconds_entry.delete(0, tk.END)
                minutes_entry.insert(0, "0")
                seconds_entry.insert(0, "0")
                
    except ValueError:
        messagebox.showwarning("Oops! 🙈", "Masukkan angka yang valid ya! 💕")

def show_graph():
    """Menampilkan grafik progres Pomodoro."""
    global tasks
    if not tasks:
        messagebox.showwarning("Oops! 🙈", "Kamu harus punya setidaknya 1 task di To-Do List untuk melihat grafik!")
        return

    graph_win = tk.Toplevel()
    graph_win.title("📊 Grafik Progress")
    graph_win.geometry("600x500")
    graph_win.configure(bg="#FFE5EC")

    title_label = tk.Label(graph_win, text="🌸 Progress Kamu Hari Ini 🌸", font=("Comic Sans MS", 14, "bold"), bg="#FFE5EC", fg="#FF69B4")
    title_label.pack(pady=15)

    info_label = tk.Label(graph_win, text=f"Total Pomodoro: {pomodoro_count} sesi 🍓", font=("Comic Sans MS", 11, "bold"), bg="#FFE5EC", fg="#FF1493")
    info_label.pack(pady=5)

    canvas = tk.Canvas(graph_win, width=550, height=350, bg="#FFF5F8", highlightthickness=3, highlightbackground="#FFB6D9")
    canvas.pack(pady=10)

    if pomodoro_count == 0:
        canvas.create_text(275, 100, text="Belum ada sesi pomodoro 🥺", font=("Comic Sans MS", 14, "bold"), fill="#FF69B4")
        canvas.create_text(275, 130, text="Cara melihat grafik:", font=("Comic Sans MS", 11, "bold"), fill="#FF1493")
        canvas.create_text(275, 155, text="1️⃣ Selesaikan 1 sesi timer", font=("Comic Sans MS", 10), fill="#666")
        canvas.create_text(275, 175, text="2️⃣ Klik OK pada popup notifikasi", font=("Comic Sans MS", 10), fill="#666")
        canvas.create_text(275, 195, text="3️⃣ Lihat grafik lagi! 💖", font=("Comic Sans MS", 10), fill="#666")
        
        close_btn = tk.Button(graph_win, text="✨ Tutup", font=("Comic Sans MS", 10, "bold"), bg="#FF69B4", fg="white", bd=3, padx=20, pady=8, cursor="hand2", command=graph_win.destroy)
        close_btn.pack(pady=10)
        return

    # Hitung dimensi grafik
    margin_left = 60
    margin_right = 40
    margin_top = 40
    margin_bottom = 60
    graph_width = 550 - margin_left - margin_right
    graph_height = 350 - margin_top - margin_bottom
    
    max_duration = 30
    if completed_pomodoro:
        for item in completed_pomodoro:
            if isinstance(item, dict) and 'duration' in item:
                max_duration = max(max_duration, item['duration'])
            elif not isinstance(item, dict):
                max_duration = max(max_duration, 25) 
    
    max_duration += 5 
    
    step_x = graph_width // (pomodoro_count + 1)

    # Background grid & Axes
    canvas.create_text(275, 20, text="📈 Grafik Durasi Pomodoro", font=("Comic Sans MS", 11, "bold"), fill="#FF69B4")

    for i in range(6):
        y = margin_top + (i * graph_height // 5)
        canvas.create_line(margin_left, y, 550 - margin_right, y, fill="#FFE5EC", width=1, dash=(4, 4))
        duration_label = int(max_duration * (5 - i) / 5)
        canvas.create_text(margin_left - 20, y, text=f"{duration_label}m", font=("Arial", 8), fill="#999")

    canvas.create_line(margin_left, margin_top + graph_height, 550 - margin_right, margin_top + graph_height, fill="#FF69B4", width=2)
    canvas.create_line(margin_left, margin_top, margin_left, margin_top + graph_height, fill="#FF69B4", width=2)
    
    canvas.create_text(margin_left - 35, margin_top + graph_height // 2, text="Durasi\n(menit)", font=("Arial", 9, "bold"), fill="#FF69B4", angle=90)
    canvas.create_text(margin_left + graph_width // 2, margin_top + graph_height + 45, text="Sesi Pomodoro", font=("Arial", 9, "bold"), fill="#FF69B4")

    # Plot data
    prev_x, prev_y = None, None
    for i in range(pomodoro_count):
        x = margin_left + (i + 1) * step_x
        
        if isinstance(completed_pomodoro[i], dict):
            duration = completed_pomodoro[i].get('duration', 25)
            time_text = completed_pomodoro[i].get('time', '')
        else:
            duration = 25
            time_text = completed_pomodoro[i] if i < len(completed_pomodoro) else ''
        
        y = margin_top + graph_height - (duration / max_duration * graph_height)

        if prev_x is not None and prev_y is not None:
            canvas.create_line(prev_x, prev_y, x, y, fill="#FF69B4", width=3, smooth=True)
        
        canvas.create_oval(x - 6, y - 6, x + 6, y + 6, fill="#FF1493", outline="#FFB6D9", width=2)
        canvas.create_text(x, y, text="♡", font=("Arial", 9, "bold"), fill="white")
        
        canvas.create_text(x, margin_top + graph_height + 12, text=f"#{i + 1}", font=("Comic Sans MS", 9, "bold"), fill="#FF69B4")
        canvas.create_text(x, margin_top + graph_height + 28, text=time_text, font=("Arial", 7), fill="#999")
        canvas.create_text(x, margin_top + graph_height + 40, text=f"{duration:.1f}m", font=("Arial", 7, "bold"), fill="#FF1493")

        prev_x, prev_y = x, y
    
    close_btn = tk.Button(graph_win, text="✨ Tutup", font=("Comic Sans MS", 10, "bold"), bg="#FF69B4", fg="white", bd=3, padx=20, pady=8, cursor="hand2", command=graph_win.destroy)
    close_btn.pack(pady=10)


# --- GUI UTAMA ---
root = tk.Tk()
root.title("🍓 Pomodoro Timer")
root.geometry("750x600")
root.configure(bg="#FFE5EC")
root.resizable(True, True)

root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(0, weight=1)
root.grid_columnconfigure(1, weight=1)

pomodoro = PomodoroTimer(root)

# HEADER
header_frame = tk.Frame(root, bg="#FF69B4", height=50)
header_frame.grid(row=0, column=0, columnspan=2, sticky="ew")
header_frame.grid_propagate(False)

header_deco = tk.Label(header_frame, text="✿ ❀ ✿ ❀ ✿ ❀ ✿ ❀ ✿ ❀ ✿", font=("Arial", 7), bg="#FF69B4", fg="#FFE5EC")
header_deco.pack(pady=(2, 0))

title_label = tk.Label(header_frame, text="🍓 Pomodoro Timer 🍓", font=("Comic Sans MS", 15, "bold"), bg="#FF69B4", fg="white")
title_label.pack()

subtitle_label = tk.Label(header_frame, text="ayo lebih produktif~", font=("Comic Sans MS", 7, "italic"), bg="#FF69B4", fg="#FFE5EC")
subtitle_label.pack()

# LEFT COLUMN: TIMER
left_frame = tk.Frame(root, bg="#FFE5EC")
left_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
# Pomodoro counter
counter_frame = tk.Frame(left_frame, bg="white", bd=2, relief="solid")
counter_frame.pack(fill="x", pady=(0, 5))

pomodoro_counter_label = tk.Label(counter_frame, text=f"🍓 Pomodoro Hari Ini: {pomodoro_count} 🍓", font=("Comic Sans MS", 9, "bold"), bg="white", fg="#FF1493", pady=3)
pomodoro_counter_label.pack()

# Timer frame
timer_outer = tk.Frame(left_frame, bg="#FF69B4", bd=2)
timer_outer.pack(fill="x", pady=(0, 5))

timer_frame = tk.Frame(timer_outer, bg="#FFF0F5")
timer_frame.pack(fill="both", padx=2, pady=2)

timer_title = tk.Label(timer_frame, text="⏰ Timer ⏰", font=("Comic Sans MS", 9, "bold"), bg="#FFF0F5", fg="#FF69B4", pady=2)
timer_title.pack()

# Timer display
timer_display_frame = tk.Frame(timer_frame, bg="#FFB6D9")
timer_display_frame.pack(pady=3, padx=10, fill="x")

timer_inner = tk.Frame(timer_display_frame, bg="#FF69B4")
timer_inner.pack(pady=2, padx=2, fill="x")

timer_label = tk.Label(timer_inner, text="00:00", font=("Comic Sans MS", 36, "bold"), bg="#FF69B4", fg="white", pady=3)
timer_label.pack()

# Control buttons
control_frame = tk.Frame(timer_frame, bg="#FFF0F5")
control_frame.pack(pady=4)

pause_btn = create_cute_button(control_frame, "Pause", pomodoro.pause_timer, "#DA70D6", "⏸")
pause_btn.pack(side="left", padx=3)

reset_btn = create_cute_button(control_frame, "Reset", pomodoro.reset_timer, "#FFB6C1", "↻")
reset_btn.pack(side="left", padx=3)

# Custom timer
custom_frame = tk.Frame(timer_frame, bg="#FFF0F5")
custom_frame.pack(pady=4)

tk.Label(custom_frame, text="💕 Custom: ", font=("Comic Sans MS", 7, "bold"), bg="#FFF0F5", fg="#FF69B4").pack(side="left", padx=2)

tk.Label(custom_frame, text="Menit:", font=("Comic Sans MS", 7), bg="#FFF0F5", fg="#FF69B4").pack(side="left", padx=(0,1))

minutes_entry = tk.Entry(custom_frame, width=3, font=("Comic Sans MS", 9, "bold"), bg="white", fg="#FF69B4", bd=1, relief="solid", insertbackground="#FF69B4", justify="center")
minutes_entry.pack(side="left", padx=1)
minutes_entry.insert(0, "0")

tk.Label(custom_frame, text="Detik:", font=("Comic Sans MS", 7), bg="#FFF0F5", fg="#FF69B4").pack(side="left", padx=(3,1))

seconds_entry = tk.Entry(custom_frame, width=3, font=("Comic Sans MS", 9, "bold"), bg="white", fg="#FF69B4", bd=1, relief="solid", insertbackground="#FF69B4", justify="center")
seconds_entry.pack(side="left", padx=1)
seconds_entry.insert(0, "0")

# Custom button panggil start_custom_timer yang sudah ada cek tasks
custom_button = create_cute_button(custom_frame, "Mulai", start_custom_timer, "#FF1493", "▶")
custom_button.pack(side="left", padx=3)

# Preset buttons
preset_label = tk.Label(timer_frame, text="✨ Pilihan Cepat ✨", font=("Comic Sans MS", 8, "bold"), bg="#FFF0F5", fg="#FF69B4")
preset_label.pack(pady=(4,2))

preset_frame = tk.Frame(timer_frame, bg="#FFF0F5")
preset_frame.pack(pady=3)

# Preset buttons sekarang panggil check_tasks_and_start
work_button = create_cute_button(preset_frame, "25 min", lambda: check_tasks_and_start(25), "#FF1493", "🍓")
work_button.pack(side="left", padx=2)

break_button = create_cute_button(preset_frame, "5 min", lambda: check_tasks_and_start(5), "#FFB6D9", "🧋")
break_button.pack(side="left", padx=2)

long_break = create_cute_button(preset_frame, "15 min", lambda: check_tasks_and_start(15), "#DA70D6", "🌸")
long_break.pack(side="left", padx=2)

# TOMBOL GRAFIK (Sekarang ada cek tasks di fungsi show_graph)
graph_btn_frame = tk.Frame(left_frame, bg="#FF1493", bd=2, relief="raised")
graph_btn_frame.pack(fill="x", pady=(5, 3))

show_graph_btn = tk.Button(graph_btn_frame, text="📊 LIHAT GRAFIK 🌸", command=show_graph, font=("Comic Sans MS", 8, "bold"), bg="#FF1493", fg="white", bd=0, padx=10, pady=6, cursor="hand2", activebackground="#C71585")
show_graph_btn.pack(fill="x", padx=2, pady=2)

# TOMBOL RECYCLE BIN
recycle_btn_frame = tk.Frame(left_frame, bg="#DA70D6", bd=2, relief="raised")
recycle_btn_frame.pack(fill="x", pady=(3, 3))

recycle_btn = tk.Button(recycle_btn_frame, text="🗑 BUKA SAMPAH TASK 🗑", command=open_recycle_bin, font=("Comic Sans MS", 8, "bold"), bg="#DA70D6", fg="white", bd=0, padx=10, pady=6, cursor="hand2", activebackground="#C71585")
recycle_btn.pack(fill="x", padx=2, pady=2)


# TOMBOL SAVE DATA MANUAL 
save_manual_btn = tk.Button(left_frame, text="💾 SIMPAN DATA 💾", command=lambda: [save_data(), messagebox.showinfo("Tersimpan! ✨", f"Data berhasil disimpan secara manual di:\n{data_file}")], font=("Comic Sans MS", 8, "bold"), bg="#DA70D6", fg="white", bd=0, padx=10, pady=6, cursor="hand2", activebackground="#C71585")
save_manual_btn.pack(fill="x", pady=(3, 3), padx=0) 

# TOMBOL RESET SEMUA DATA
reset_data_btn = tk.Button(left_frame, text="🗑 RESET DATA HARIAN 🗑", command=reset_all_data, font=("Comic Sans MS", 8, "bold"), bg="#C71585", fg="white", bd=0, padx=10, pady=6, cursor="hand2", activebackground="#8B0000")
reset_data_btn.pack(fill="x", pady=(3, 5), padx=0)


# RIGHT COLUMN: TO-DO LIST
right_frame = tk.Frame(root, bg="#FFE5EC")
right_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

# To-do list
todo_outer = tk.Frame(right_frame, bg="#FF69B4", bd=2)
todo_outer.pack(fill="both", expand=True)

todo_frame = tk.Frame(todo_outer, bg="#FFF0F5")
todo_frame.pack(fill="both", expand=True, padx=2, pady=2)

todo_title = tk.Label(todo_frame, text="📝 To-Do List 📝", font=("Comic Sans MS", 10, "bold"), bg="#FFF0F5", fg="#FF69B4", pady=3)
todo_title.pack()

# Task entry
entry_frame = tk.Frame(todo_frame, bg="#FFF0F5")
entry_frame.pack(fill="x", padx=8, pady=(3, 5))

task_entry = tk.Entry(entry_frame, font=("Comic Sans MS", 9), bg="white", fg="#FF69B4", bd=2, relief="solid", insertbackground="#FF69B4")
task_entry.pack(side="left", fill="x", expand=True, padx=(0, 3))

# Tombol Tambah yang sudah otomatis menambahkan tanggal
add_btn = create_cute_button(entry_frame, "Tambah Tugas", add_task, "#FF69B4", "➕")
add_btn.pack(side="left")

# Task list
list_frame = tk.Frame(todo_frame, bg="#FFF0F5")
list_frame.pack(fill="both", expand=True, padx=8, pady=(0, 5))

scrollbar = tk.Scrollbar(list_frame)
scrollbar.pack(side="right", fill="y")

task_list = tk.Listbox(list_frame, font=("Comic Sans MS", 9), bg="white", fg="#FF1493", selectbackground="#FFB6D9", selectforeground="#FF1493", bd=2, relief="solid", highlightthickness=0, yscrollcommand=scrollbar.set)
task_list.pack(side="left", fill="both", expand=True)
scrollbar.config(command=task_list.yview)

update_task_list()

# Task controls
task_control_frame = tk.Frame(todo_frame, bg="#FFF0F5")
task_control_frame.pack(fill="x", padx=10, pady=(0, 10))

# TOMBOL MUAT DARI FILE (Sudah otomatis menambahkan tanggal)
load_btn = create_cute_button(task_control_frame, "Muat File", load_tasks_from_file, "#FF69B4", "📂")
load_btn.pack(side="left", padx=3) 

# Tombol yang sudah ada
toggle_btn = create_cute_button(task_control_frame, "Selesai", toggle_task, "#FFB6D9", "✓")
toggle_btn.pack(side="left", padx=3)

# Tombol Hapus: Sekarang memindahkan ke Recycle Bin (deleted_tasks)
remove_btn = create_cute_button(task_control_frame, "Hapus", delete_task, "#FF69B4", "🗑")
remove_btn.pack(side="left", padx=3)

clear_btn = create_cute_button(task_control_frame, "Clear", clear_completed, "#DA70D6", "✨")
clear_btn.pack(side="left", padx=3)

# Footer
footer = tk.Label(todo_frame, text="✿ Semangat ya! Kamu pasti bisa! ✿", font=("Comic Sans MS", 9, "italic"), bg="#FFF0F5", fg="#FF69B4", pady=8)
footer.pack()

# Bind keys
task_entry.bind('<Return>', lambda e: add_task())
minutes_entry.bind('<Return>', lambda e: start_custom_timer())
seconds_entry.bind('<Return>', lambda e: start_custom_timer())
task_list.bind('<Double-Button-1>', lambda e: toggle_task())


root.mainloop()