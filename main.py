from flask import Flask, render_template_string, request, redirect, url_for, session, flash
import json
import os
import re
import time
from abc import ABC, abstractmethod

# ==========================================
# KONFIGURASI APP & FILE SYSTEM
# ==========================================
app = Flask(__name__)
app.secret_key = 'hasta_design_secure_key_final_v5' 

# [UPDATED] File JSON langsung di folder project (Root)
# Tidak lagi masuk ke folder 'data/'
DB_FILE = "database.json"
USERS_FILE = "users.json"

# ==========================================
# 1. BACKEND: OOP & ALGORITMA
# ==========================================

class Person(ABC):
    def __init__(self, nama): self.nama = nama
    @abstractmethod
    def get_role(self): pass

class Mahasiswa(Person):
    def __init__(self, nama, nim, jurusan, ipk):
        super().__init__(nama)
        self.__nim = nim
        self.jurusan = jurusan
        self.ipk = float(ipk)

    @property
    def nim(self): return self.__nim
    def get_role(self): return "Mahasiswa"
    def to_dict(self):
        return {"nama": self.nama, "nim": self.__nim, "jurusan": self.jurusan, "ipk": self.ipk}

class DataManager:
    def __init__(self, db_file): self.file = db_file
    
    def load_data(self):
        if not os.path.exists(self.file): return []
        try:
            with open(self.file, 'r') as f: return json.load(f)
        except: return []

    def save_data(self, data):
        try:
            with open(self.file, 'w') as f: json.dump(data, f, indent=4)
        except Exception as e: print(f"Error saving: {e}")

    def update_data(self, old_nim, new_data_obj):
        data = self.load_data()
        for i, item in enumerate(data):
            if item['nim'] == old_nim:
                data[i] = new_data_obj.to_dict()
                self.save_data(data)
                return True
        return False

    def shell_sort(self, data, key='ipk', ascending=True):
        n = len(data)
        gap = n // 2
        while gap > 0:
            for i in range(gap, n):
                temp = data[i]
                j = i
                val_j_gap = data[j - gap][key]
                val_temp = temp[key]
                if isinstance(val_j_gap, str): val_j_gap = val_j_gap.lower()
                if isinstance(val_temp, str): val_temp = val_temp.lower()
                
                if ascending:
                    while j >= gap and val_j_gap > val_temp:
                        data[j] = data[j - gap]
                        j -= gap
                        if j >= gap: val_j_gap = data[j - gap][key] if not isinstance(data[j-gap][key], str) else data[j-gap][key].lower()
                else:
                    while j >= gap and val_j_gap < val_temp:
                        data[j] = data[j - gap]
                        j -= gap
                        if j >= gap: val_j_gap = data[j - gap][key] if not isinstance(data[j-gap][key], str) else data[j-gap][key].lower()
                data[j] = temp
            gap //= 2
        return data

    def bubble_sort(self, data, key='ipk'):
        n = len(data)
        for i in range(n):
            for j in range(0, n - i - 1):
                val_j = data[j][key]
                val_j1 = data[j+1][key]
                if isinstance(val_j, str): val_j = val_j.lower()
                if isinstance(val_j1, str): val_j1 = val_j1.lower()
                if val_j < val_j1: 
                    data[j], data[j + 1] = data[j + 1], data[j]
        return data

    def binary_search(self, data, target_nim):
        sorted_data = sorted(data, key=lambda x: x['nim'])
        low = 0
        high = len(sorted_data) - 1
        while low <= high:
            mid = (low + high) // 2
            if sorted_data[mid]['nim'] == target_nim: return [sorted_data[mid]]
            elif sorted_data[mid]['nim'] < target_nim: low = mid + 1
            else: high = mid - 1
        return []

    def linear_search(self, data, keyword):
        return [d for d in data if keyword.lower() in d['nama'].lower()]

db_manager = DataManager(DB_FILE)

def load_users():
    if not os.path.exists(USERS_FILE): return {}
    try:
        with open(USERS_FILE, 'r') as f: return json.load(f)
    except: return {}

def save_user(username, password, recovery):
    users = load_users()
    users[username] = {"password": password, "recovery": recovery}
    try:
        with open(USERS_FILE, 'w') as f: json.dump(users, f)
    except Exception as e: print(f"Error saving user: {e}")

# ==========================================
# 2. FRONTEND: CSS & TEMPLATES (FIXED Z-INDEX & ANIMATION)
# ==========================================

COMMON_HEAD = """
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Portal Akademik v1.0</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: {
                extend: {
                    colors: {
                        darkblue: '#020617',
                        primary: '#3b82f6',
                        secondary: '#06b6d4'
                    },
                    animation: {
                        'float': 'float 6s ease-in-out infinite',
                        'pulse-slow': 'pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite',
                    },
                    keyframes: {
                        float: {
                            '0%, 100%': { transform: 'translateY(0)' },
                            '50%': { transform: 'translateY(-20px)' },
                        }
                    }
                }
            }
        }
    </script>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;700;800&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
    <style>
        body { font-family: 'Outfit', sans-serif; transition: background-color 0.5s ease, color 0.5s ease; }
        
        /* THEME BACKGROUNDS */
        .theme-bg-dark {
            background-color: #020617;
            background-image: 
                radial-gradient(at 0% 0%, hsla(253,16%,7%,1) 0, transparent 50%), 
                radial-gradient(at 50% 100%, hsla(225,39%,30%,0.4) 0, transparent 50%), 
                radial-gradient(at 100% 0%, hsla(339,49%,30%,0.3) 0, transparent 50%);
        }
        .theme-bg-light {
            background-color: #f8fafc;
            background-image: 
                radial-gradient(at 0% 0%, hsla(210, 100%, 96%, 1) 0, transparent 50%), 
                radial-gradient(at 100% 100%, hsla(230, 100%, 97%, 1) 0, transparent 50%);
        }

        /* GLASSMORPHISM - Lebih Solid di Dark Mode agar tidak transparan berlebih */
        .glass {
            backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        html.dark .glass {
            background: rgba(15, 23, 42, 0.6); 
            border: 1px solid rgba(255, 255, 255, 0.08);
            color: #f8fafc;
        }
        html:not(.dark) .glass {
            background: rgba(255, 255, 255, 0.85);
            border: 1px solid rgba(203, 213, 225, 0.6);
            color: #1e293b;
        }

        /* INPUTS */
        .input-modern { transition: all 0.3s ease; }
        html.dark .input-modern { background: rgba(2, 6, 23, 0.8); border: 1px solid rgba(255,255,255,0.1); color: white; }
        html:not(.dark) .input-modern { background: white; border: 1px solid #cbd5e1; color: #0f172a; }
        .input-modern:focus { border-color: #06b6d4; box-shadow: 0 0 0 4px rgba(6, 182, 212, 0.1); outline: none; }
        
        /* ANIMATION UTILS */
        .hover-scale { transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); cursor: pointer; }
        .hover-scale:hover { transform: scale(1.05); }
        .hover-scale:active { transform: scale(0.95); }

        .grad-text { background: linear-gradient(135deg, #22d3ee, #818cf8); -webkit-background-clip: text; color: transparent; }
        
        /* DIALOG FIX - Z-Index sangat tinggi */
        dialog { 
            z-index: 9999 !important; 
            position: fixed;
            top: 50%; left: 50%; transform: translate(-50%, -50%);
            margin: 0;
        }
        dialog::backdrop { 
            background: rgba(0,0,0,0.8); 
            backdrop-filter: blur(8px);
            z-index: 9998 !important;
        }
    </style>
    <script>
        function initTheme() {
            if (localStorage.theme === 'dark' || (!('theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
                document.documentElement.classList.add('dark');
                document.body.classList.add('theme-bg-dark');
            } else {
                document.documentElement.classList.remove('dark');
                document.body.classList.add('theme-bg-light');
            }
        }
        function toggleTheme() {
            if (document.documentElement.classList.contains('dark')) {
                document.documentElement.classList.remove('dark');
                document.body.classList.remove('theme-bg-dark');
                document.body.classList.add('theme-bg-light');
                localStorage.theme = 'light';
            } else {
                document.documentElement.classList.add('dark');
                document.body.classList.add('theme-bg-dark');
                document.body.classList.remove('theme-bg-light');
                localStorage.theme = 'dark';
            }
        }

        function updateClock() {
            const now = new Date();
            const timeEl = document.getElementById('realtime-clock');
            if(timeEl) {
                timeEl.innerHTML = `
                    <div class="flex flex-col items-end">
                        <span class="text-[10px] font-bold opacity-60 uppercase tracking-widest">${now.toLocaleDateString('id-ID', {weekday: 'long', day: 'numeric', month: 'long'})}</span>
                        <span class="text-xl font-bold font-mono tracking-wider grad-text">${now.toLocaleTimeString('id-ID', {hour: '2-digit', minute:'2-digit', second:'2-digit'}).replace(/\./g, ':')}</span>
                    </div>`;
            }
        }
        setInterval(updateClock, 1000);
        window.onload = () => { initTheme(); updateClock(); };
    </script>
</head>
"""

LANDING_HTML = """
<!DOCTYPE html>
<html lang="id" class="dark">
""" + COMMON_HEAD + """
<body class="theme-bg-dark text-slate-200 overflow-hidden relative">
    <div class="overlay-base flex flex-col justify-center items-center h-screen z-50 relative">
        <div class="absolute w-[500px] h-[500px] bg-cyan-500/10 rounded-full blur-[120px] top-0 left-0 animate-pulse-slow"></div>
        <div class="absolute w-[500px] h-[500px] bg-purple-500/10 rounded-full blur-[120px] bottom-0 right-0 animate-pulse-slow"></div>

        <div class="glass p-1 rounded-3xl mb-8 intro-el opacity-0 transform translate-y-10">
            <div class="bg-gradient-to-r from-cyan-500 to-blue-600 rounded-2xl p-4">
                <i class="fa-solid fa-cube text-4xl text-white animate-float"></i>
            </div>
        </div>

        <div class="text-5xl md:text-7xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-white to-slate-400 mb-4 opacity-0 intro-el transform translate-y-10 text-center">PORTAL AKADEMIK</div>
        <div class="text-lg md:text-xl font-mono text-cyan-400 opacity-0 intro-el tracking-[0.3em] uppercase text-center">Data Structure & Algorithm</div>
        
        <div class="mt-16 w-64 h-1 bg-slate-800 rounded-full overflow-hidden intro-el opacity-0">
            <div class="h-full bg-cyan-500 animate-[loading_2s_ease-in-out_infinite] w-1/3 rounded-full"></div>
        </div>
    </div>
    <script>
        const tl = gsap.timeline({ onComplete: () => window.location.href = "/login" });
        tl.to('.intro-el', { opacity: 1, y: 0, duration: 1.5, stagger: 0.2, ease: "power3.out" })
          .to('.intro-el', { opacity: 0, scale: 0.95, duration: 1, stagger: 0.1, delay: 1.5, ease: "power2.in" });
    </script>
    <style>
        @keyframes loading { 0% { transform: translateX(-100%); } 100% { transform: translateX(300%); } }
    </style>
</body>
</html>
"""

AUTH_HTML = """
<!DOCTYPE html>
<html lang="id" class="dark">
""" + COMMON_HEAD + """
<body class="flex items-center justify-center min-h-screen p-4 theme-bg-dark transition-colors duration-500">
    <button onclick="toggleTheme()" class="fixed top-6 right-6 w-12 h-12 rounded-full glass flex items-center justify-center hover-scale z-50 group">
        <i class="fa-solid fa-sun block dark:hidden text-yellow-500 text-xl group-hover:rotate-180 transition-transform"></i>
        <i class="fa-solid fa-moon hidden dark:block text-blue-300 text-xl group-hover:-rotate-12 transition-transform"></i>
    </button>

    {% with messages = get_flashed_messages() %}
      {% if messages %}
        <div id="toast" class="fixed top-6 left-6 z-50 glass px-6 py-4 rounded-2xl border-l-4 border-red-500 shadow-2xl flex items-center gap-3">
            <i class="fa-solid fa-triangle-exclamation text-red-500"></i>
            <span class="font-bold text-red-500">{{ messages[0] }}</span>
        </div>
      {% endif %}
    {% endwith %}

    <div class="glass w-full max-w-md p-10 rounded-[30px] shadow-2xl relative overflow-hidden group">
        <div class="absolute inset-0 bg-gradient-to-tr from-cyan-500/5 to-purple-500/5 opacity-0 group-hover:opacity-100 transition duration-700 pointer-events-none"></div>

        <div class="text-center mb-8 relative z-10">
            <div class="inline-flex p-4 rounded-3xl bg-gradient-to-br from-slate-800 to-black border border-slate-700 mb-6 shadow-xl">
                <i class="fa-solid fa-cube text-4xl text-cyan-400"></i>
            </div>
            <h1 class="text-3xl font-extrabold mb-2 dark:text-white text-slate-900">Selamat Datang</h1>
            <p class="text-sm dark:text-slate-400 text-slate-500">Portal Data Mahasiswa v1.0</p>
        </div>

        <div class="relative z-10">
            <div id="login-form" class="space-y-5">
                <form action="/login" method="POST" class="space-y-5">
                    <div class="hover-scale"><input type="text" name="username" placeholder="Username" required class="input-modern w-full p-4 rounded-2xl font-semibold"></div>
                    <div class="relative hover-scale">
                        <input type="password" id="login-pass" name="password" placeholder="Password" required class="input-modern w-full p-4 rounded-2xl pr-12 font-semibold">
                        <button type="button" onclick="togglePass('login-pass', this)" class="absolute right-4 top-4 text-slate-400 hover:text-cyan-500 transition p-1"><i class="fa-regular fa-eye text-lg"></i></button>
                    </div>
                    <button type="submit" class="w-full bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 text-white font-bold py-4 rounded-2xl shadow-lg hover-scale tracking-wide">MASUK</button>
                </form>
                <div class="flex justify-between text-xs dark:text-slate-400 text-slate-600 mt-8 font-bold">
                    <button onclick="switchView('register')" class="hover:text-cyan-500 transition">Buat Akun</button>
                    <button onclick="switchView('forgot')" class="hover:text-cyan-500 transition">Lupa Password?</button>
                </div>
            </div>

            <div id="register-form" class="space-y-6 hidden">
                <h2 class="text-2xl font-bold text-center mb-6 dark:text-white text-slate-900">Registrasi</h2>
                <form action="/register" method="POST" class="space-y-4">
                    <input type="text" name="username" placeholder="Buat Username" required class="input-modern w-full p-4 rounded-2xl">
                    <div class="relative">
                        <input type="password" id="reg-pass" name="password" placeholder="Buat Password" required class="input-modern w-full p-4 rounded-2xl pr-12">
                        <button type="button" onclick="togglePass('reg-pass', this)" class="absolute right-4 top-4 text-slate-400 hover:text-cyan-500"><i class="fa-regular fa-eye"></i></button>
                    </div>
                    <input type="text" name="recovery" placeholder="Kode Pemulihan" required class="input-modern w-full p-4 rounded-2xl">
                    <button type="submit" class="w-full bg-gradient-to-r from-purple-600 to-pink-600 text-white font-bold py-4 rounded-2xl shadow-lg hover-scale">DAFTAR</button>
                </form>
                <button onclick="switchView('login')" class="w-full text-sm dark:text-slate-400 text-slate-600 hover:text-cyan-500 mt-4 font-bold">Kembali</button>
            </div>

            <div id="forgot-form" class="space-y-6 hidden">
                <h2 class="text-2xl font-bold text-center mb-6 dark:text-white text-slate-900">Reset Password</h2>
                <form action="/reset-password" method="POST" class="space-y-4">
                    <input type="text" name="username" placeholder="Username" required class="input-modern w-full p-4 rounded-2xl">
                    <input type="text" name="recovery" placeholder="Kode Pemulihan" required class="input-modern w-full p-4 rounded-2xl">
                    <input type="password" name="new_password" placeholder="Password Baru" required class="input-modern w-full p-4 rounded-2xl">
                    <button type="submit" class="w-full bg-slate-700 hover:bg-slate-600 text-white font-bold py-4 rounded-2xl transition hover-scale">RESET</button>
                </form>
                <button onclick="switchView('login')" class="w-full text-sm dark:text-slate-400 text-slate-600 hover:text-cyan-500 mt-4 font-bold">Batal</button>
            </div>
        </div>
    </div>
    <script>
        function togglePass(inputId, btn) {
            const input = document.getElementById(inputId);
            const icon = btn.querySelector('i');
            if (input.type === "password") { input.type = "text"; icon.classList.remove('fa-eye'); icon.classList.add('fa-eye-slash'); } 
            else { input.type = "password"; icon.classList.remove('fa-eye-slash'); icon.classList.add('fa-eye'); }
        }
        function switchView(view) {
            const views = ['login', 'register', 'forgot'];
            const current = views.find(v => !document.getElementById(v+'-form').classList.contains('hidden'));
            gsap.to('#' + current + '-form', { opacity: 0, x: -30, duration: 0.3, onComplete: () => {
                views.forEach(v => document.getElementById(v+'-form').classList.add('hidden'));
                const target = document.getElementById(view+'-form');
                target.classList.remove('hidden');
                gsap.fromTo(target, {opacity: 0, x: 30}, {opacity: 1, x: 0, duration: 0.4});
            }});
        }
        setTimeout(() => { const t = document.getElementById('toast'); if(t) gsap.to(t, {opacity:0, y:-20, onComplete:()=>t.remove()}); }, 4000);
    </script>
</body>
</html>
"""

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="id" class="dark">
""" + COMMON_HEAD + """
<body class="pb-32 theme-bg-dark transition-colors duration-500">
    
    {% if show_welcome %}
    <div class="fixed inset-0 z-[99999] bg-black/90 backdrop-blur-3xl flex justify-center items-center" id="welcome-overlay">
        <div class="text-center relative">
            <div class="absolute inset-0 bg-cyan-500/20 blur-[100px] rounded-full animate-pulse-slow"></div>
            <div class="text-2xl text-slate-400 mb-4 welcome-el opacity-0 transform translate-y-8 font-light tracking-widest uppercase">Selamat Datang</div>
            <div class="text-6xl md:text-8xl font-black text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 via-blue-500 to-purple-600 welcome-el opacity-0 transform translate-y-8 capitalize">{{ session['username'] }}</div>
        </div>
    </div>
    {% endif %}

    <dialog id="editModal" class="glass p-8 rounded-[30px] w-full max-w-md shadow-2xl overflow-hidden">
        <div class="flex justify-between items-center mb-8">
            <h3 class="text-2xl font-bold dark:text-white text-slate-900 flex items-center gap-3">
                <i class="fa-solid fa-pen-to-square text-cyan-500"></i> Edit Data
            </h3>
            <button onclick="closeEditModal()" class="w-10 h-10 rounded-full bg-slate-500/10 hover:bg-red-500 hover:text-white dark:text-slate-400 text-slate-600 transition flex items-center justify-center"><i class="fa-solid fa-xmark text-lg"></i></button>
        </div>
        <form action="/edit" method="POST" class="space-y-5">
            <input type="hidden" id="edit_old_nim" name="old_nim">
            <div>
                <label class="text-xs font-bold dark:text-slate-400 text-slate-500 uppercase ml-2 mb-1 block">Nama Lengkap</label>
                <input type="text" id="edit_nama" name="nama" required class="input-modern w-full p-4 rounded-2xl font-bold">
            </div>
            <div>
                <label class="text-xs font-bold dark:text-slate-400 text-slate-500 uppercase ml-2 mb-1 block">NIM (Terkunci)</label>
                <input type="text" id="edit_nim" name="nim" readonly class="input-modern w-full p-4 rounded-2xl opacity-60 cursor-not-allowed font-mono">
            </div>
            <div>
                <label class="text-xs font-bold dark:text-slate-400 text-slate-500 uppercase ml-2 mb-1 block">Jurusan</label>
                 <select id="edit_jurusan" name="jurusan" class="input-modern w-full p-4 rounded-2xl cursor-pointer dark:text-white text-slate-900 font-bold">
                    <option class="dark:bg-slate-900 bg-white">Teknik Informatika</option>
                    <option class="dark:bg-slate-900 bg-white">Sistem Informasi</option>
                    <option class="dark:bg-slate-900 bg-white">Teknik Elektro</option>
                    <option class="dark:bg-slate-900 bg-white">Akuntansi</option>
                </select>
            </div>
             <div>
                <label class="text-xs font-bold dark:text-slate-400 text-slate-500 uppercase ml-2 mb-1 block">IPK</label>
                <input type="number" step="0.01" id="edit_ipk" name="ipk" required class="input-modern w-full p-4 rounded-2xl font-bold">
            </div>
            <button type="submit" class="w-full bg-gradient-to-r from-cyan-600 to-blue-600 text-white font-bold py-4 rounded-2xl shadow-lg hover:shadow-cyan-500/30 hover:scale-[1.02] transition-all duration-300">SIMPAN PERUBAHAN</button>
        </form>
    </dialog>

    <nav class="fixed top-0 w-full z-40 glass px-6 py-4 flex justify-between items-center shadow-lg border-b dark:border-white/5 border-slate-200/50">
        <div class="flex items-center gap-4 cursor-pointer group">
            <div class="w-12 h-12 rounded-2xl bg-gradient-to-br from-slate-800 to-black border border-slate-700 flex items-center justify-center shadow-xl group-hover:rotate-12 transition duration-500">
                <i class="fa-solid fa-cube text-2xl text-cyan-400"></i>
            </div>
            <div class="hidden md:block">
                <h1 class="font-bold text-xl dark:text-white text-slate-900 leading-none">Portal<span class="text-cyan-500">Akademik</span></h1>
                <span class="text-[10px] font-bold tracking-[0.2em] dark:text-slate-500 text-slate-400 uppercase">Student Data Center</span>
            </div>
        </div>
        
        <div class="flex items-center gap-6">
            <div id="realtime-clock" class="text-right dark:text-white text-slate-900 hidden sm:block"></div>
            <div class="h-8 w-[1px] bg-slate-500/30 hidden sm:block"></div>
            <button onclick="toggleTheme()" class="w-10 h-10 rounded-full glass flex items-center justify-center hover-scale"><i class="fa-solid fa-sun block dark:hidden text-yellow-500"></i><i class="fa-solid fa-moon hidden dark:block text-blue-300"></i></button>
            <div class="hidden md:block text-right">
                <span class="text-[10px] uppercase font-bold dark:text-slate-500 text-slate-400">Admin</span>
                <div class="text-sm font-bold text-cyan-500 capitalize">{{ session['username'] }}</div>
            </div>
            <a href="/logout" class="w-10 h-10 md:w-auto md:px-5 md:py-2.5 rounded-xl bg-red-500/10 hover:bg-red-500 text-red-500 hover:text-white transition hover-scale flex items-center justify-center gap-2 font-bold"><i class="fa-solid fa-power-off"></i> <span class="hidden md:block">Logout</span></a>
        </div>
    </nav>

    <div class="container mx-auto mt-36 px-4">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
            <div class="glass p-8 rounded-[30px] flex items-center gap-6 hover-scale group relative overflow-hidden">
                <div class="absolute -right-10 -top-10 w-32 h-32 bg-blue-500/10 rounded-full blur-2xl group-hover:bg-blue-500/20 transition"></div>
                <div class="w-16 h-16 rounded-2xl bg-blue-500/10 text-blue-500 flex items-center justify-center text-3xl shadow-inner"><i class="fa-solid fa-users"></i></div>
                <div><h3 class="text-xs font-bold uppercase dark:text-slate-500 text-slate-400 tracking-wider">Total Mahasiswa</h3><p class="text-4xl font-black dark:text-white text-slate-900">{{ data|length }}</p></div>
            </div>
            <div class="glass p-8 rounded-[30px] flex items-center gap-6 hover-scale group relative overflow-hidden">
                <div class="absolute -right-10 -top-10 w-32 h-32 bg-emerald-500/10 rounded-full blur-2xl group-hover:bg-emerald-500/20 transition"></div>
                <div class="w-16 h-16 rounded-2xl bg-emerald-500/10 text-emerald-500 flex items-center justify-center text-3xl shadow-inner"><i class="fa-solid fa-chart-pie"></i></div>
                <div><h3 class="text-xs font-bold uppercase dark:text-slate-500 text-slate-400 tracking-wider">Rata-rata IPK</h3><p class="text-4xl font-black dark:text-white text-slate-900">{{ "%.2f"|format(avg_ipk) }}</p></div>
            </div>
             <div class="glass p-8 rounded-[30px] flex items-center gap-6 hover-scale group relative overflow-hidden">
                <div class="absolute -right-10 -top-10 w-32 h-32 bg-purple-500/10 rounded-full blur-2xl group-hover:bg-purple-500/20 transition"></div>
                <div class="w-16 h-16 rounded-2xl bg-purple-500/10 text-purple-500 flex items-center justify-center text-3xl shadow-inner"><i class="fa-solid fa-bolt"></i></div>
                <div><h3 class="text-xs font-bold uppercase dark:text-slate-500 text-slate-400 tracking-wider">Kecepatan Sort</h3><p class="text-2xl font-black dark:text-white text-slate-900 font-mono">{% if exec_time is not none %}{{ "%.4f"|format(exec_time) }}s{% else %}--{% endif %}</p></div>
            </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
            <div class="lg:col-span-4 glass p-8 rounded-[30px] h-fit sticky top-36 border dark:border-white/5 border-slate-200/50">
                 <div class="flex items-center gap-4 mb-8 pb-6 border-b dark:border-white/10 border-slate-200">
                    <div class="w-10 h-10 rounded-xl bg-cyan-500/10 text-cyan-500 flex items-center justify-center text-xl"><i class="fa-solid fa-plus"></i></div>
                    <div><h2 class="text-xl font-bold dark:text-white text-slate-900">Input Data</h2><p class="text-xs dark:text-slate-500 text-slate-400">Tambah mahasiswa baru</p></div>
                </div>
                {% if msg %}<div class="bg-red-500/10 text-red-500 text-xs p-4 rounded-xl mb-6 font-bold flex items-center gap-3"><i class="fa-solid fa-triangle-exclamation text-lg"></i> {{ msg }}</div>{% endif %}
                
                <form action="/add" method="POST" class="space-y-5">
                    <div class="hover-scale"><input type="text" name="nama" placeholder="Nama Lengkap" required class="input-modern w-full p-4 rounded-2xl font-bold"></div>
                    <div class="hover-scale"><input type="text" name="nim" placeholder="NIM (10-15 Angka)" required class="input-modern w-full p-4 rounded-2xl font-mono text-sm font-bold"></div>
                     <div class="hover-scale">
                        <select name="jurusan" class="input-modern w-full p-4 rounded-2xl cursor-pointer dark:text-white text-slate-900 font-bold">
                            <option class="dark:bg-slate-900 bg-white" disabled selected>Pilih Jurusan</option>
                            <option class="dark:bg-slate-900 bg-white">Teknik Informatika</option>
                            <option class="dark:bg-slate-900 bg-white">Sistem Informasi</option>
                            <option class="dark:bg-slate-900 bg-white">Teknik Elektro</option>
                            <option class="dark:bg-slate-900 bg-white">Akuntansi</option>
                        </select>
                    </div>
                    <div class="hover-scale"><input type="number" step="0.01" name="ipk" placeholder="IPK (0.00 - 4.00)" required class="input-modern w-full p-4 rounded-2xl font-bold"></div>
                    <button type="submit" class="w-full bg-cyan-600 hover:bg-cyan-500 text-white font-bold py-4 rounded-2xl shadow-lg hover-scale mt-4 tracking-wide">SIMPAN DATA</button>
                </form>

                <div class="mt-10 pt-6 border-t dark:border-white/5 border-slate-200">
                    <div class="grid grid-cols-2 gap-4">
                        <a href="/sort/bubble" class="hover-scale glass bg-slate-500/5 hover:bg-blue-500/10 dark:text-slate-300 text-slate-600 hover:text-blue-500 text-xs py-4 rounded-2xl text-center transition flex flex-col items-center gap-2 font-bold">
                            <i class="fa-solid fa-arrow-down-short-wide text-xl"></i> Bubble Sort
                        </a>
                        <a href="/sort/shell" class="hover-scale glass bg-slate-500/5 hover:bg-purple-500/10 dark:text-slate-300 text-slate-600 hover:text-purple-500 text-xs py-4 rounded-2xl text-center transition flex flex-col items-center gap-2 font-bold">
                            <i class="fa-solid fa-arrow-down-wide-short text-xl"></i> Shell Sort
                        </a>
                    </div>
                     <a href="/dashboard" class="hover-scale block glass bg-slate-500/5 hover:bg-slate-500/20 dark:text-slate-300 text-slate-600 py-3 rounded-2xl text-xs transition flex items-center justify-center gap-2 font-bold mt-4">
                        <i class="fa-solid fa-rotate"></i> Reset View
                    </a>
                </div>
            </div>

            <div class="lg:col-span-8 glass rounded-[30px] overflow-hidden flex flex-col min-h-[700px] border dark:border-white/5 border-slate-200/50">
                 <div class="p-8 border-b dark:border-white/10 border-slate-200 flex flex-col sm:flex-row gap-6 justify-between items-center dark:bg-slate-900/30 bg-white/30">
                     <div><h2 class="font-bold dark:text-white text-slate-900 text-xl">Database Mahasiswa</h2><p class="text-xs dark:text-slate-500 text-slate-400 mt-1">Kelola data akademik secara real-time</p></div>
                    <form action="/search" method="GET" class="flex w-full sm:w-auto relative hover-scale shadow-sm">
                        <select name="type" class="dark:bg-slate-800 bg-white text-xs dark:text-white text-slate-900 border dark:border-slate-700 border-slate-300 rounded-l-2xl px-4 outline-none cursor-pointer font-bold">
                            <option value="name">Nama</option>
                            <option value="nim">NIM</option>
                        </select>
                        <input type="text" name="q" placeholder="Cari data..." class="dark:bg-slate-900/50 bg-white border dark:border-slate-700 border-slate-300 px-5 py-3 text-sm dark:text-white text-slate-900 outline-none w-full sm:w-64 focus:border-cyan-500 font-bold">
                        <button type="submit" class="bg-cyan-600 px-6 py-3 rounded-r-2xl text-white hover:bg-cyan-500 transition"><i class="fa-solid fa-magnifying-glass"></i></button>
                    </form>
                </div>

                <div class="overflow-x-auto flex-1">
                    <table class="w-full text-left text-sm">
                        <thead class="dark:bg-slate-900/80 bg-slate-100/90 dark:text-slate-400 text-slate-500 text-xs uppercase font-black tracking-wider sticky top-0 backdrop-blur-md z-10">
                            <tr>
                                <th class="px-8 py-6">Mahasiswa</th>
                                <th class="px-6 py-6">NIM</th>
                                <th class="px-6 py-6 hidden md:table-cell">Jurusan</th>
                                <th class="px-6 py-6">IPK</th>
                                <th class="px-6 py-6 text-center">Aksi</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y dark:divide-slate-800/50 divide-slate-200">
                            {% for mhs in data %}
                            <tr class="hover:bg-cyan-500/5 transition group">
                                <td class="px-8 py-5">
                                    <div class="font-bold dark:text-white text-slate-900 text-base group-hover:text-cyan-500 transition">{{ mhs.nama }}</div>
                                    <div class="md:hidden text-xs text-slate-500 mt-1 font-bold">{{ mhs.jurusan }}</div>
                                </td>
                                <td class="px-6 py-5 font-mono text-cyan-600 dark:text-cyan-400 font-bold">{{ mhs.nim }}</td>
                                <td class="px-6 py-5 dark:text-slate-400 text-slate-600 hidden md:table-cell font-medium">{{ mhs.jurusan }}</td>
                                <td class="px-6 py-5">
                                     <span class="px-4 py-1.5 rounded-full text-xs font-bold shadow-sm {{ 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20' if mhs.ipk >= 3.5 else ('bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20' if mhs.ipk >= 3.0 else 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border border-rose-500/20') }}">
                                        {{ mhs.ipk }}
                                    </span>
                                </td>
                                <td class="px-6 py-5 text-center flex items-center justify-center gap-3">
                                    <button onclick="openEditModal('{{ mhs.nim }}', '{{ mhs.nama }}', '{{ mhs.jurusan }}', '{{ mhs.ipk }}')" class="w-10 h-10 rounded-xl bg-blue-500/10 text-blue-500 hover:bg-blue-500 hover:text-white transition flex items-center justify-center hover-scale shadow-sm"><i class="fa-solid fa-pen-to-square"></i></button>
                                    <a href="/delete/{{ mhs.nim }}" onclick="return confirm('Yakin hapus {{ mhs.nama }}?')" class="w-10 h-10 rounded-xl bg-red-500/10 text-red-500 hover:bg-red-500 hover:text-white transition flex items-center justify-center hover-scale shadow-sm"><i class="fa-solid fa-trash-can"></i></a>
                                </td>
                            </tr>
                            {% else %}
                            <tr><td colspan="5" class="text-center py-40 dark:text-slate-500 text-slate-400 flex flex-col items-center justify-center gap-4"><div class="w-20 h-20 rounded-full bg-slate-500/10 flex items-center justify-center text-3xl"><i class="fa-regular fa-folder-open"></i></div><span class="font-bold">Belum ada data mahasiswa</span></td></tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <footer class="text-center mt-24 pt-10 border-t dark:border-white/5 border-slate-200">
            <div class="flex flex-col md:flex-row justify-between items-center gap-6">
                <div class="text-sm dark:text-slate-500 text-slate-600 font-medium">
                    &copy; 2024 <span class="font-bold dark:text-white text-slate-900">Portal Akademik v1.0</span>. All rights reserved.
                </div>
                <div class="flex gap-4">
                    <a href="https://www.instagram.com/hasta_241011400076_unpam/#" target="_blank" class="w-12 h-12 rounded-2xl glass flex items-center justify-center dark:text-slate-400 text-slate-600 transition-all duration-300 hover:scale-110 hover:-translate-y-1 hover:text-pink-500 hover:shadow-[0_0_20px_rgba(236,72,153,0.4)] group">
                        <i class="fa-brands fa-instagram text-2xl group-hover:animate-pulse"></i>
                    </a>
                    
                    <a href="https://linktr.ee/servatius_hasta_kristanto" target="_blank" class="w-12 h-12 rounded-2xl glass flex items-center justify-center dark:text-slate-400 text-slate-600 transition-all duration-300 hover:scale-110 hover:-translate-y-1 hover:text-green-500 hover:shadow-[0_0_20px_rgba(34,197,94,0.4)] group">
                        <i class="fa-solid fa-tree text-xl group-hover:animate-pulse"></i>
                    </a>
                    
                    <a href="https://github.com/Hasta-kun" target="_blank" class="w-12 h-12 rounded-2xl glass flex items-center justify-center dark:text-slate-400 text-slate-600 transition-all duration-300 hover:scale-110 hover:-translate-y-1 dark:hover:text-white hover:text-black hover:shadow-[0_0_20px_rgba(255,255,255,0.4)] group">
                        <i class="fa-brands fa-github text-2xl group-hover:animate-pulse"></i>
                    </a>
                </div>
            </div>
        </footer>
    </div>

    <script>
        const welcome = document.getElementById('welcome-overlay');
        if(welcome) {
            gsap.to('.welcome-el', { opacity: 1, y: 0, duration: 1.5, stagger: 0.3, ease: "power3.out" });
            gsap.to(welcome, { opacity: 0, duration: 1, delay: 3, pointerEvents: "none", ease: "power2.inOut", onComplete: () => welcome.remove() });
        }

        const editModal = document.getElementById('editModal');
        function openEditModal(nim, nama, jurusan, ipk) {
            document.getElementById('edit_old_nim').value = nim;
            document.getElementById('edit_nim').value = nim;
            document.getElementById('edit_nama').value = nama;
            document.getElementById('edit_jurusan').value = jurusan;
            document.getElementById('edit_ipk').value = ipk;
            editModal.showModal();
            gsap.fromTo(editModal, {opacity:0, scale:0.9, y: 20}, {opacity:1, scale:1, y: 0, duration:0.4, ease:"back.out(1.2)"});
        }
        function closeEditModal() { gsap.to(editModal, {opacity:0, scale:0.95, duration:0.3, onComplete:() => editModal.close()}); }
        editModal.addEventListener('click', (e) => { 
            const rect = editModal.getBoundingClientRect();
            if (e.clientX < rect.left || e.clientX > rect.right || e.clientY < rect.top || e.clientY > rect.bottom) closeEditModal();
        });
    </script>
</body>
</html>
"""

# ==========================================
# 3. CONTROLLER
# ==========================================

@app.route('/')
def landing():
    if session.get('logged_in'): return redirect('/dashboard')
    return render_template_string(LANDING_HTML)

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'): return redirect('/login')
    show_welcome = session.get('first_login', False)
    if show_welcome: session['first_login'] = False
    data = db_manager.load_data()
    avg_ipk = sum(d['ipk'] for d in data) / len(data) if data else 0
    exec_time = request.args.get('exec_time', type=float)
    return render_template_string(DASHBOARD_HTML, data=data, show_welcome=show_welcome, avg_ipk=avg_ipk, exec_time=exec_time)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users and users[username]['password'] == password:
            session['logged_in'] = True
            session['username'] = username
            session['first_login'] = True
            return redirect('/dashboard')
        flash("Username atau Password salah!")
        return redirect('/login')
    return render_template_string(AUTH_HTML)

@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('username')
    password = request.form.get('password')
    recovery = request.form.get('recovery')
    users = load_users()
    if username in users: flash("Username sudah digunakan!")
    else:
        save_user(username, password, recovery)
        flash("Akun berhasil dibuat! Silakan login.")
    return redirect('/login')

@app.route('/reset-password', methods=['POST'])
def reset_pass():
    username = request.form.get('username')
    recovery = request.form.get('recovery')
    new_pass = request.form.get('new_password')
    users = load_users()
    if username in users and users[username]['recovery'] == recovery:
        users[username]['password'] = new_pass
        with open(USERS_FILE, 'w') as f: json.dump(users, f)
        flash("Password berhasil direset.")
    else: flash("Kode pemulihan salah!")
    return redirect('/login')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/add', methods=['POST'])
def add_data():
    if not session.get('logged_in'): return redirect('/login')
    nama = request.form['nama']
    nim = request.form['nim']
    jurusan = request.form['jurusan']
    ipk = request.form['ipk']
    if not re.match(r"^\d{10,15}$", nim):
        flash("NIM harus 10-15 digit angka!")
        return redirect('/dashboard')
    try:
        if not (0 <= float(ipk) <= 4.0): raise ValueError
    except:
        flash("IPK tidak valid (0.00 - 4.00)!")
        return redirect('/dashboard')
    current_data = db_manager.load_data()
    if any(d['nim'] == nim for d in current_data):
        flash("NIM tersebut sudah terdaftar!")
        return redirect('/dashboard')
    mhs = Mahasiswa(nama, nim, jurusan, ipk)
    current_data.append(mhs.to_dict())
    db_manager.save_data(current_data)
    return redirect('/dashboard')

@app.route('/edit', methods=['POST'])
def edit_data():
    if not session.get('logged_in'): return redirect('/login')
    old_nim = request.form['old_nim']
    nama = request.form['nama']
    jurusan = request.form['jurusan']
    ipk = request.form['ipk']
    try:
        if not (0 <= float(ipk) <= 4.0): raise ValueError
    except:
        flash("IPK tidak valid!")
        return redirect('/dashboard')
    mhs_update = Mahasiswa(nama, old_nim, jurusan, ipk)
    if db_manager.update_data(old_nim, mhs_update): flash("Data berhasil diperbarui!")
    else: flash("Data tidak ditemukan!")
    return redirect('/dashboard')

@app.route('/delete/<nim>')
def delete_data(nim):
    if not session.get('logged_in'): return redirect('/login')
    data = db_manager.load_data()
    new_data = [d for d in data if d['nim'] != nim]
    db_manager.save_data(new_data)
    flash("Data berhasil dihapus!")
    return redirect('/dashboard')

@app.route('/sort/<algo>')
def sort_data(algo):
    if not session.get('logged_in'): return redirect('/login')
    data = db_manager.load_data()
    start_time = time.time()
    if algo == 'bubble': data = db_manager.bubble_sort(data, key='ipk') 
    elif algo == 'shell': data = db_manager.shell_sort(data, key='ipk', ascending=False)
    end_time = time.time()
    exec_time = end_time - start_time
    avg_ipk = sum(d['ipk'] for d in data) / len(data) if data else 0
    return render_template_string(DASHBOARD_HTML, data=data, show_welcome=False, avg_ipk=avg_ipk, exec_time=exec_time)

@app.route('/search')
def search_data():
    if not session.get('logged_in'): return redirect('/login')
    q = request.args.get('q')
    search_type = request.args.get('type')
    data = db_manager.load_data()
    start_time = time.time()
    if search_type == 'nim': hasil = db_manager.binary_search(data, q)
    else: hasil = db_manager.linear_search(data, q)
    end_time = time.time()
    exec_time = end_time - start_time
    avg_ipk = sum(d['ipk'] for d in hasil) / len(hasil) if hasil else 0
    return render_template_string(DASHBOARD_HTML, data=hasil, show_welcome=False, avg_ipk=avg_ipk, exec_time=exec_time)

if __name__ == '__main__':
    if not os.path.exists(USERS_FILE):
        save_user("admin", "admin123", "kode_rahasia")
    app.run(host='0.0.0.0', port=8080)