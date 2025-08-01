import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyttsx3
import speech_recognition as sr
import random
import string
import ssl
import smtplib
from email.message import EmailMessage
import os
from PyPDF2 import PdfReader
import threading

registered_users = {}

EMAIL_SENDER = 'subhasripatro2004@gmail.com'
APP_PASSWORD = 'mzng ndcm shrs zfxo'

role_questions = {
    "Software Engineer": [
        ("Explain OOP concepts.", "OOP means Object Oriented Programming."),
        ("What is a deadlock?", "Two processes wait for each other forever."),
        ("How does garbage collection work?", "Frees unused memory automatically."),
    ],
    "Data Analyst": [
        ("What is data cleaning?", "Removing wrong or duplicate data."),
        ("Explain SQL joins.", "Combines rows from tables."),
        ("How do you handle missing data?", "Fill or remove missing values."),
    ]
}

class AIInterviewBot:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Interview Bot")
        self.root.geometry("1000x700")
        self.root.configure(bg="#121212")

        self.username_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.show_password = tk.BooleanVar()
        self.otp_var = tk.StringVar()
        self.role_var = tk.StringVar()
        self.generated_otp = ""
        self.resume_path = ""
        self.questions = []
        self.answers = []
        self.q_index = 0

        self.frames = {}
        for F in (SignUpPage, LoginPage, OTPPage, UploadPage, InterviewPage):
            frame = F(parent=self.root, controller=self)
            self.frames[F.__name__] = frame
            frame.place(relwidth=1, relheight=1)

        self.show_frame("SignUpPage")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()

    def register_user(self, username, email, password):
        if email in registered_users:
            messagebox.showinfo("Info", "User already exists. Please log in.")
            self.show_frame("LoginPage")
        else:
            registered_users[email] = {'password': password, 'username': username}
            messagebox.showinfo("Success", "Registered! Please login.")
            self.show_frame("LoginPage")

    def login_user(self, email, password):
        if registered_users.get(email) and registered_users[email]['password'] == password:
            self.send_otp(email)
            self.show_frame("OTPPage")
        else:
            messagebox.showerror("Login Failed", "Invalid credentials.")

    def send_otp(self, email):
        self.generated_otp = ''.join(random.choices(string.digits, k=6))
        try:
            msg = EmailMessage()
            msg.set_content(f"Your OTP is: {self.generated_otp}")
            msg['Subject'] = 'Your OTP'
            msg['From'] = EMAIL_SENDER
            msg['To'] = email
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as server:
                server.login(EMAIL_SENDER, APP_PASSWORD)
                server.send_message(msg)
            messagebox.showinfo("OTP Sent", f"OTP sent to {email}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send OTP: {e}")

    def verify_otp(self, otp):
        if otp == self.generated_otp:
            self.show_frame("UploadPage")
        else:
            messagebox.showerror("Error", "Incorrect OTP!")

    def start_interview(self):
        if not self.resume_path or not self.role_var.get():
            messagebox.showerror("Error", "Upload resume and select role!")
            return

        self.questions = role_questions.get(self.role_var.get(), []).copy()

        # Extract project from resume
        try:
            reader = PdfReader(self.resume_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            for line in text.split("\n"):
                if "project" in line.lower():
                    self.questions.insert(0, (f"Tell me about this: {line.strip()}", "Describe the project."))
                    break
        except:
            pass

        self.questions.append(("Write a Python function to add two numbers.", "def add(a,b): return a+b"))

        random.shuffle(self.questions)
        self.answers = []
        self.q_index = 0

        self.show_frame("InterviewPage")
        self.frames["InterviewPage"].ask_next_question()

    def send_report(self):
        answers_text = "\n\n".join(
            [f"Q: {q}\nA: {a}" for q, a in zip([q for q, a in self.questions], self.answers)]
        )
        try:
            msg = EmailMessage()
            msg.set_content(f"Your Interview Report:\n\n{answers_text}")
            msg['Subject'] = 'Your AI Interview Report'
            msg['From'] = EMAIL_SENDER
            msg['To'] = self.email_var.get()
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as server:
                server.login(EMAIL_SENDER, APP_PASSWORD)
                server.send_message(msg)
            messagebox.showinfo("Sent", f"Report sent to {self.email_var.get()}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send report: {e}")


class SignUpPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#121212")
        self.controller = controller

        card = tk.Frame(self, bg="#1e1e1e", padx=40, pady=40)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="🤖 AI INTERVIEW BOT", font=("Segoe UI", 25, "bold"),
                 bg="#1e1e1e", fg="#ffffff").pack(pady=(0, 20))

        tk.Label(card, text="Name:", font=("Segoe UI", 16), bg="#1e1e1e", fg="#ffffff").pack()
        tk.Entry(card, textvariable=controller.username_var, font=("Segoe UI", 16),
                 bg="#ffffff").pack(fill="x", pady=5)

        tk.Label(card, text="Email:", font=("Segoe UI", 16), bg="#1e1e1e", fg="#ffffff").pack()
        tk.Entry(card, textvariable=controller.email_var, font=("Segoe UI", 16),
                 bg="#ffffff").pack(fill="x", pady=5)

        tk.Label(card, text="Password:", font=("Segoe UI", 16), bg="#1e1e1e", fg="#ffffff").pack()
        pw_entry = tk.Entry(card, textvariable=controller.password_var, font=("Segoe UI", 16),
                            bg="#ffffff", show="*")
        pw_entry.pack(fill="x", pady=5)

        def toggle_pw(): pw_entry.config(show="" if controller.show_password.get() else "*")
        tk.Checkbutton(card, text="Show Password", variable=controller.show_password,
                       bg="#1e1e1e", fg="#ffffff", command=toggle_pw).pack()

        tk.Button(card, text="Sign Up", font=("Segoe UI", 16),
                  command=lambda: controller.register_user(
                      controller.username_var.get(),
                      controller.email_var.get(),
                      controller.password_var.get()
                  )).pack(fill="x", pady=10)

        tk.Button(card, text="Already have an account? Login", font=("Segoe UI", 12),
                  command=lambda: controller.show_frame("LoginPage")).pack()


class LoginPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#121212")
        self.controller = controller

        card = tk.Frame(self, bg="#1e1e1e", padx=40, pady=40)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="🔒 Login", font=("Segoe UI", 25, "bold"),
                 bg="#1e1e1e", fg="#ffffff").pack(pady=(0, 20))

        tk.Label(card, text="Email:", font=("Segoe UI", 16),
                 bg="#1e1e1e", fg="#ffffff").pack()
        tk.Entry(card, textvariable=controller.email_var, font=("Segoe UI", 16),
                 bg="#ffffff").pack(fill="x", pady=5)

        tk.Label(card, text="Password:", font=("Segoe UI", 16),
                 bg="#1e1e1e", fg="#ffffff").pack()
        pw_entry = tk.Entry(card, textvariable=controller.password_var, font=("Segoe UI", 16),
                            bg="#ffffff", show="*")
        pw_entry.pack(fill="x", pady=5)

        def toggle_pw(): pw_entry.config(show="" if controller.show_password.get() else "*")
        tk.Checkbutton(card, text="Show Password", variable=controller.show_password,
                       bg="#1e1e1e", fg="#ffffff", command=toggle_pw).pack()

        tk.Button(card, text="Login", font=("Segoe UI", 16),
                  command=lambda: controller.login_user(
                      controller.email_var.get(),
                      controller.password_var.get()
                  )).pack(fill="x", pady=10)

        tk.Button(card, text="New here? Sign Up",
                  font=("Segoe UI", 12),
                  command=lambda: controller.show_frame("SignUpPage")).pack(pady=5)


class OTPPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#121212")
        self.controller = controller
        card = tk.Frame(self, bg="#1e1e1e", padx=40, pady=40)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="🔑 OTP Verification", font=("Segoe UI", 25, "bold"),
                 bg="#1e1e1e", fg="#ffffff").pack(pady=(0, 20))

        tk.Entry(card, textvariable=controller.otp_var, font=("Segoe UI", 16),
                 bg="#ffffff").pack(fill="x", pady=5)

        tk.Button(card, text="Verify OTP", font=("Segoe UI", 16),
                  command=lambda: controller.verify_otp(controller.otp_var.get())).pack(fill="x")


class UploadPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#121212")
        self.controller = controller
        card = tk.Frame(self, bg="#1e1e1e", padx=40, pady=40)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="📄 Upload Resume", font=("Segoe UI", 25, "bold"),
                 bg="#1e1e1e", fg="#ffffff").pack(pady=(0, 20))

        tk.Button(card, text="Choose File", font=("Segoe UI", 16),
                   command=self.upload_file).pack(fill="x", pady=5)
        self.file_label = tk.Label(card, text="No file chosen", font=("Segoe UI", 12),
                                   bg="#1e1e1e", fg="#ffffff")
        self.file_label.pack()

        tk.Label(card, text="Choose Role:", font=("Segoe UI", 16),
                 bg="#1e1e1e", fg="#ffffff").pack(pady=(20, 5))
        self.role_menu = ttk.Combobox(card, textvariable=controller.role_var,
                                      values=list(role_questions.keys()), state="readonly",
                                      font=("Segoe UI", 16))
        self.role_menu.pack(fill="x", pady=5)

        tk.Button(card, text="Start Interview", font=("Segoe UI", 16),
                  command=controller.start_interview).pack(fill="x", pady=10)

    def upload_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if file_path:
            self.controller.resume_path = file_path
            self.file_label.config(text=os.path.basename(file_path))


class InterviewPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#121212")
        self.controller = controller

        self.question_label = tk.Label(self, text="", font=("Segoe UI", 20, "bold"),
                                       fg="white", bg="#121212", wraplength=800, justify="center")
        self.question_label.pack(pady=20)

        self.answer_text = tk.Text(self, height=10, width=80, font=("Segoe UI", 14))
        self.timer_label = tk.Label(self, text="", font=("Segoe UI", 16), fg="red", bg="#121212")

        self.language_label = tk.Label(self, text="Choose Language:", font=("Segoe UI", 16),
                                       bg="#121212", fg="#ffffff")
        self.language_var = tk.StringVar()
        self.language_menu = ttk.Combobox(self, textvariable=self.language_var, state="readonly",
                                          values=["Python", "Java", "C++"], font=("Segoe UI", 14))

        self.next_button = tk.Button(self, text="Submit", font=("Segoe UI", 16),
                                     command=self.submit_answer)

    def ask_next_question(self):
        if self.controller.q_index >= len(self.controller.questions):
            self.question_label.config(
                text=f"✅ Interview Complete, {self.controller.username_var.get()}! Check your email.")
            self.answer_text.pack_forget()
            self.timer_label.pack_forget()
            self.language_label.pack_forget()
            self.language_menu.pack_forget()
            self.next_button.pack_forget()
            self.controller.send_report()
            return

        question, self.correct_answer = self.controller.questions[self.controller.q_index]
        self.question_label.config(text=question)

        if "Write" in question:
            self.answer_text.delete("1.0", tk.END)
            self.answer_text.pack(pady=10)
            self.language_label.pack(pady=5)
            self.language_menu.pack(pady=5)
            self.timer_label.pack()
            self.next_button.pack(pady=10)
            self.start_timer(5 * 60)
        else:
            self.answer_text.pack_forget()
            self.language_label.pack_forget()
            self.language_menu.pack_forget()
            self.timer_label.pack_forget()
            self.next_button.pack_forget()

            threading.Thread(target=self.speak_and_listen, args=(question,)).start()

    def speak_and_listen(self, question):
        engine = pyttsx3.init()
        engine.say(f"{self.controller.username_var.get()}, {question}")
        engine.runAndWait()

        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
                answer = recognizer.recognize_google(audio)
            except:
                answer = ""

        if not answer:
            answer = f"(No answer) Correct: {self.correct_answer}"

        self.controller.answers.append(answer)
        self.controller.q_index += 1

        self.controller.root.after(500, self.ask_next_question)

    def submit_answer(self):
        answer = self.answer_text.get("1.0", tk.END).strip()
        if not answer:
            answer = f"(No answer) Correct: {self.correct_answer}"

        self.controller.answers.append(answer)
        self.controller.q_index += 1
        self.ask_next_question()

    def start_timer(self, seconds):
        self.remaining = seconds
        self.update_timer()

    def update_timer(self):
        mins, secs = divmod(self.remaining, 60)
        self.timer_label.config(text=f"Time Left: {mins}m {secs}s")
        if self.remaining <= 0:
            self.submit_answer()
        else:
            self.remaining -= 1
            self.after(1000, self.update_timer)


root = tk.Tk()
app = AIInterviewBot(root)
root.mainloop()
