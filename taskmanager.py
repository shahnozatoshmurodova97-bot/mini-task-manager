"""Mini Task Manager: jarayonlar ro'yxati, CPU va RAM ko'rsatkichi."""
import tkinter as tk
from tkinter import ttk, messagebox

import psutil

YANGILASH_MS = 2000  # har 2 soniyada yangilanadi


class TaskManager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mini Task Manager")
        self.geometry("650x500")

        # Yuqori qator: umumiy CPU va RAM
        self.yuklama = ttk.Label(self, font=("Segoe UI", 12, "bold"))
        self.yuklama.pack(pady=8)

        qator = ttk.Frame(self)
        qator.pack(fill="x", padx=8, pady=(0, 6))
        ttk.Label(qator, text="Qidiruv:").pack(side="left")
        self.qidiruv = tk.StringVar()
        ttk.Entry(qator, textvariable=self.qidiruv).pack(
            side="left", fill="x", expand=True, padx=6)
        self.qidiruv.trace_add("write", lambda *_: self.royxatni_chizish())

        # Jadval va aylantirish chizig'i
        ramka = ttk.Frame(self)
        ramka.pack(fill="both", expand=True, padx=8)
        self.jadval = ttk.Treeview(
            ramka, columns=("pid", "nomi", "cpu", "xotira"),
            show="headings", selectmode="browse")
        for ustun, sarlavha, eni in (("pid", "PID", 70), ("nomi", "Nomi", 280),
                                     ("cpu", "CPU %", 90), ("xotira", "Xotira (MB)", 120)):
            self.jadval.heading(ustun, text=sarlavha,
                                command=lambda u=ustun: self.saralash(u))
            self.jadval.column(ustun, width=eni)
        surgich = ttk.Scrollbar(ramka, command=self.jadval.yview)
        self.jadval.configure(yscrollcommand=surgich.set)
        self.jadval.pack(side="left", fill="both", expand=True)
        surgich.pack(side="right", fill="y")

        ttk.Button(self, text="Jarayonni tugatish",
                   command=self.tugatish).pack(pady=8)

        self.jarayonlar = []
        self.saralash_ustuni, self.teskari = "xotira", True
        psutil.cpu_percent()  # birinchi o'lchov (boshlang'ich nuqta)
        self.yangilash()

    def yangilash(self):
        """Ma'lumotlarni o'qiydi va 2 soniyadan keyin o'zini qayta chaqiradi."""
        yadrolar = psutil.cpu_count() or 1
        natija = []
        for p in psutil.process_iter():
            if p.pid == 0:  # System Idle Process kerak emas
                continue
            try:
                natija.append((p.pid, p.name(), p.cpu_percent() / yadrolar,
                               p.memory_info().rss / 1024 ** 2))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue  # ruxsat yo'q yoki jarayon yopilgan
        # Xotira bo'yicha kamayish tartibida
        self.jarayonlar = sorted(natija, key=lambda j: j[3], reverse=True)
        self.yuklama.config(
            text=f"CPU: {psutil.cpu_percent():.1f}%    "
                 f"RAM: {psutil.virtual_memory().percent:.1f}%    "
                 f"Jarayonlar: {len(natija)}")
        self.royxatni_chizish()
        self.after(YANGILASH_MS, self.yangilash)

    def saralash(self, ustun):
        """Sarlavha bosilganda saralaydi, qayta bosilsa tartib almashadi."""
        if ustun == self.saralash_ustuni:
            self.teskari = not self.teskari
        else:
            self.saralash_ustuni = ustun
            self.teskari = ustun in ("cpu", "xotira")
        self.royxatni_chizish()

    def royxatni_chizish(self):
        """Qatorlarni joyida yangilaydi, shuning uchun tanlov yo'qolmaydi."""
        korinadigan = self.jarayonlar
        matn = self.qidiruv.get().strip().lower()
        korinadigan = [j for j in korinadigan if matn in j[1].lower()]
        k = ("pid", "nomi", "cpu", "xotira").index(self.saralash_ustuni)
        korinadigan = sorted(
            korinadigan, reverse=self.teskari,
            key=lambda j: j[k].lower() if k == 1 else j[k])
        yangi = {str(j[0]) for j in korinadigan}
        for iid in self.jadval.get_children():
            if iid not in yangi:
                self.jadval.delete(iid)
        for orin, (pid, nomi, cpu, xotira) in enumerate(korinadigan):
            iid = str(pid)
            qiymat = (pid, nomi, f"{cpu:.1f}", f"{xotira:.1f}")
            if self.jadval.exists(iid):
                self.jadval.item(iid, values=qiymat)
                self.jadval.move(iid, "", orin)
            else:
                self.jadval.insert("", orin, iid=iid, values=qiymat)

    def tugatish(self):
        """Tanlangan jarayonni tasdiqdan keyin tugatadi."""
        tanlov = self.jadval.selection()
        if not tanlov:
            messagebox.showinfo("Diqqat", "Avval jarayonni tanlang.")
            return
        try:
            p = psutil.Process(int(tanlov[0]))
            nomi = p.name()
            if messagebox.askyesno("Tasdiqlash", f"{nomi} (PID {p.pid}) tugatilsinmi?"):
                p.terminate()
        except psutil.NoSuchProcess:
            messagebox.showinfo("Diqqat", "Bu jarayon allaqachon yopilgan.")
        except psutil.AccessDenied:
            messagebox.showerror("Xato", "Bu jarayonni tugatishga ruxsat yo'q.")


if __name__ == "__main__":
    TaskManager().mainloop()
