import customtkinter as ctk

from tkinter import filedialog
from tkinter import messagebox

import os
import threading

from secret_santa.data import data_retriever
from secret_santa.generator import secretsanta
from secret_santa.email_sender import email_sender
from google_auth import login_with_google


# =========================
# APP CONFIG
# =========================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class SecretSantaApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        # -------------------------
        # WINDOW
        # -------------------------

        self.title(
            "GBI Seoul Secret Santa"
        )

        self.geometry(
            "720x780"
        )

        self.resizable(
            False,
            False
        )

        # -------------------------
        # DATA
        # -------------------------

        self.participants = None
        self.matches = None
        self.csv_path = None

        # -------------------------
        # MAIN FRAME
        # -------------------------

        self.main_frame = ctk.CTkFrame(
            self,
            corner_radius=20
        )

        self.main_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        # -------------------------
        # TITLE
        # -------------------------

        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="🎅 SECRET SANTA",
            font=(
                "Arial",
                32,
                "bold"
            )
        )

        self.title_label.pack(
            pady=(30, 0)
        )

        self.subtitle_label = ctk.CTkLabel(
            self.main_frame,
            text="GBI Seoul",
            font=(
                "Arial",
                16
            )
        )

        self.subtitle_label.pack(
            pady=(0, 25)
        )

        # =========================
        # GOOGLE LOGIN SECTION
        # =========================

        self.credentials = None
        self.sender_email = None

        self.email_title = ctk.CTkLabel(
            self.main_frame,
            text="Akun Pengirim",
            font=(
                "Arial",
                18,
                "bold"
            )
        )

        self.email_title.pack(
            anchor="w",
            padx=40
        )

        self.account_label = ctk.CTkLabel(
            self.main_frame,
            text="Belum login",
            font=(
                "Arial",
                14
            )
        )

        self.account_label.pack(
            pady=(5, 10)
        )

        self.login_button = ctk.CTkButton(
            self.main_frame,
            text="🔐 Login with Google",
            command=self.start_google_login,
            width=300,
            height=45
        )

        self.login_button.pack(
            pady=(0, 20)
        )

        # =========================
        # CSV SECTION
        # =========================

        self.csv_title = ctk.CTkLabel(
            self.main_frame,
            text="Data Peserta",
            font=(
                "Arial",
                18,
                "bold"
            )
        )

        self.csv_title.pack(
            anchor="w",
            padx=40
        )

        self.choose_button = ctk.CTkButton(
            self.main_frame,
            text="📂 Pilih CSV dari Google Form",
            command=self.choose_csv,
            width=300,
            height=45
        )

        self.choose_button.pack(
            pady=(10, 5)
        )

        self.file_label = ctk.CTkLabel(
            self.main_frame,
            text="Belum ada file dipilih",
            font=(
                "Arial",
                12
            )
        )

        self.file_label.pack(
            pady=(0, 10)
        )

        self.participant_label = ctk.CTkLabel(
            self.main_frame,
            text="👥 Peserta: 0",
            font=(
                "Arial",
                17,
                "bold"
            )
        )

        self.participant_label.pack(
            pady=10
        )

        # =========================
        # GENERATE BUTTON
        # =========================

        self.generate_button = ctk.CTkButton(
            self.main_frame,
            text="🎲 GENERATE SECRET SANTA",
            command=self.generate_matches,
            width=400,
            height=55,
            font=(
                "Arial",
                17,
                "bold"
            )
        )

        self.generate_button.pack(
            pady=(20, 10)
        )

        # =========================
        # SEND BUTTON
        # =========================

        self.send_button = ctk.CTkButton(
            self.main_frame,
            text="✉ SEND EMAILS",
            command=self.start_sending,
            width=400,
            height=55,
            font=(
                "Arial",
                17,
                "bold"
            )
        )

        self.send_button.pack(
            pady=10
        )

        # =========================
        # PROGRESS
        # =========================

        self.progress = ctk.CTkProgressBar(
            self.main_frame,
            width=400
        )

        self.progress.pack(
            pady=(20, 8)
        )

        self.progress.set(0)

        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="Status: Ready",
            font=(
                "Arial",
                13
            )
        )

        self.status_label.pack(
            pady=(0, 20)
        )

    # =================================
    # CHOOSE CSV
    # =================================

    def choose_csv(self):

        file_path = filedialog.askopenfilename(

            title="Pilih file CSV",

            filetypes=[
                (
                    "CSV Files",
                    "*.csv"
                )
            ]
        )

        if not file_path:
            return

        try:

            self.participants = data_retriever(
                file_path
            )

            self.csv_path = file_path

            filename = os.path.basename(
                file_path
            )

            self.file_label.configure(
                text=filename
            )

            self.participant_label.configure(
                text=(
                    f"👥 Peserta: "
                    f"{len(self.participants)}"
                )
            )

            self.status_label.configure(
                text="Status: CSV berhasil dimuat"
            )

            # Reset matches kalau ganti CSV
            self.matches = None

            self.progress.set(0)

        except Exception as error:

            messagebox.showerror(
                "CSV Error",
                str(error)
            )

    # =================================
    # GENERATE
    # =================================

    def generate_matches(self):

        if not self.participants:

            messagebox.showwarning(
                "Belum Ada Data",
                "Silakan pilih CSV terlebih dahulu."
            )

            return

        try:

            self.matches = secretsanta(
                self.participants
            )

            self.status_label.configure(
                text=(
                    "Status: Secret Santa "
                    "berhasil digenerate 🎉"
                )
            )

            messagebox.showinfo(
                "Secret Santa Generated",
                (
                    f"Berhasil membuat pasangan untuk "
                    f"{len(self.matches)} peserta.\n\n"
                    "Klik SEND EMAILS jika sudah siap."
                )
            )

        except Exception as error:

            messagebox.showerror(
                "Generation Error",
                str(error)
            )

    # =================================
    # START SENDING
    # =================================

    def start_sending(self):

        if not self.credentials:
            messagebox.showwarning(
                "Belum Login",
                (
                    "Silakan login dengan Google "
                    "terlebih dahulu."
                )
            )

            return

        if not self.matches:
            messagebox.showwarning(
                "Belum Digenerate",
                (
                    "Generate Secret Santa "
                    "terlebih dahulu."
                )
            )

            return

        confirmed = messagebox.askyesno(

            "Konfirmasi Pengiriman",

            (
                f"Email akan dikirim ke "
                f"{len(self.matches)} peserta.\n\n"

                "Pastikan Secret Santa sudah "
                "benar sebelum melanjutkan.\n\n"

                "Kirim sekarang?"
            )
        )

        if not confirmed:
            return

        self.send_button.configure(
            state="disabled"
        )

        self.generate_button.configure(
            state="disabled"
        )

        self.choose_button.configure(
            state="disabled"
        )

        self.status_label.configure(
            text="Status: Mengirim email..."
        )

        thread = threading.Thread(
            target=self.send_emails,
            daemon=True
        )

        thread.start()

    # =================================
    # SEND EMAILS
    # =================================

    def send_emails(self):

        try:

            email_sender(

                matches=self.matches,

                credentials=self.credentials,

                progress_callback=self.update_progress
            )

            self.after(
                0,
                self.email_complete
            )


        except Exception as error:

            error_message = str(error)

            self.after(

                0,

                self.email_failed,

                error_message

            )

    # =================================
    # UPDATE PROGRESS
    # =================================

    def update_progress(
        self,
        current,
        total,
        email
    ):

        progress = current / total

        self.after(

            0,

            lambda: self.progress.set(
                progress
            )
        )

        self.after(

            0,

            lambda: self.status_label.configure(

                text=(
                    f"Status: Mengirim email "
                    f"{current}/{total}"
                )
            )
        )

    # =================================
    # COMPLETE
    # =================================

    def email_complete(self):

        self.progress.set(1)

        self.status_label.configure(

            text=(
                "Status: Semua email berhasil "
                "dikirim! 🎉"
            )
        )

        self.enable_buttons()

        messagebox.showinfo(

            "Selesai 🎉",

            (
                f"Semua {len(self.matches)} "
                "email Secret Santa "
                "berhasil dikirim!"
            )
        )

    # =================================
    # FAILED
    # =================================

    def email_failed(
        self,
        error
    ):

        self.status_label.configure(
            text="Status: Error ❌"
        )

        self.enable_buttons()

        messagebox.showerror(
            "Email Error",
            error
        )

    # =================================
    # ENABLE BUTTONS
    # =================================

    def enable_buttons(self):

        self.send_button.configure(
            state="normal"
        )

        self.generate_button.configure(
            state="normal"
        )

        self.choose_button.configure(
            state="normal"
        )

        self.login_button.configure(
            state="normal"
        )

    def start_google_login(self):

        self.login_button.configure(
            state="disabled"
        )

        self.status_label.configure(
            text="Status: Membuka Google Login..."
        )

        thread = threading.Thread(
            target=self.google_login,
            daemon=True
        )

        thread.start()

    def google_login(self):

        try:

            credentials = login_with_google()

            user_email = credentials.id_token.get(
                "email"
            ) if credentials.id_token else None

            self.after(
                0,
                lambda: self.google_login_success(
                    credentials,
                    user_email
                )
            )

        except Exception as error:

            error_message = str(error)

            self.after(

                0,

                self.google_login_failed,

                error_message

            )

    def google_login_success(
            self,
            credentials,
            email
    ):

        self.credentials = credentials

        if email:

            self.sender_email = email

            self.account_label.configure(
                text=f"Logged in as: {email}"
            )

        else:

            self.account_label.configure(
                text="Google login berhasil"
            )

        self.login_button.configure(
            text="✓ Google Account Connected"
        )

        self.status_label.configure(
            text="Status: Google account connected 🎉"
        )

    def google_login_failed(
            self,
            error
    ):

        self.login_button.configure(
            state="normal"
        )

        self.status_label.configure(
            text="Status: Google login gagal ❌"
        )

        messagebox.showerror(
            "Google Login Error",
            error
        )


# =========================
# RUN
# =========================

if __name__ == "__main__":

    app = SecretSantaApp()

    app.mainloop()
