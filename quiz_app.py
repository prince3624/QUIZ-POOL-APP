import tkinter as tk
from tkinter import simpledialog, messagebox, filedialog
import time
import os
# --- SQLite Integration ---
import database 
# --- Reportlab imports (PDF generation logic is kept for now) ---
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import black, red, green, blue, darkblue, lightgrey
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT


class QuizPoolApp:
   def __init__(self, root):

       self.root = root
       self.root.title("Quiz Pool App")
       self.root.geometry("500x500")
       self.root.minsize(500, 550)  
       
       # Define fonts and colors
       self.font_title = ("Segoe UI", 20, "bold")
       self.font_subtitle = ("Segoe UI", 16, "bold")
       self.font_label = ("Segoe UI", 12)
       self.font_button = ("Segoe UI", 13, "bold")
       self.btn_bg_teacher = "#007bff"
       self.btn_bg_student = "#28a745"
       self.btn_bg_danger = "#dc3545"
       self.btn_bg_neutral = "#6c757d"
       self.btn_fg = "white"
       self.frame_bg_light = "#f5f7fa"
       self.frame_bg_dark = "#1e3c72"

       # --- SQLITE CHANGES ---
       self.quiz_data = {}  
       self.TEACHER_PASSWORD = "prince"  
       
       # Initialize student details
       self.student_name = ""
       self.student_id = ""
       self.student_section = ""
       self.student_intake = ""
       self.student_university = ""

       # Load data using the database module
       self.load_quiz_data()  
       self.main_menu()

   def clear_widgets(self):
       for widget in self.root.winfo_children():
           widget.destroy()

   def styled_button(self, text, command, bg=None, fg=None, width=25, parent=None, ipady=8):
       if parent is None:
           parent = self.root
       btn = tk.Button(
           parent,
           text=text,
           command=command,
           bg=bg if bg else self.btn_bg_neutral,
           fg=fg if fg else self.btn_fg,
           font=self.font_button,
           width=width,
           relief="flat",  
           bd=0,  
           activebackground="#555",  
           cursor="hand2",  
       )
       return btn

   def draw_gradient_background(self, start_color="#1e3c72", end_color="#2a5298"):
       canvas = tk.Canvas(self.root, highlightthickness=0)
       canvas.place(x=0, y=0, relwidth=1, relheight=1)
       self.root.update_idletasks()
       r1, g1, b1 = self.root.winfo_rgb(start_color)
       r2, g2, b2 = self.root.winfo_rgb(end_color)
       r1, g1, b1 = r1/256, g1/256, b1/256
       r2, g2, b2 = r2/256, g2/256, b2/256
       height = self.root.winfo_height()
       width = self.root.winfo_width()
       for i in range(height):
           r = int(r1 + (r2 - r1) * (i / height))
           g = int(g1 + (g2 - g1) * (i / height))
           b = int(b1 + (b2 - b1) * (i / height))
           color = f'#{r:02x}{g:02x}{b:02x}'
           canvas.create_line(0, i, width, i, fill=color)
       return canvas

   def create_scrollable_area(self, parent_frame, bg_color=None, padx=20, pady=10):
       if bg_color is None:
           bg_color = self.frame_bg_light
       scroll_container = tk.Frame(parent_frame, bg=bg_color)
       scroll_container.pack(fill="both", expand=True, padx=padx, pady=pady)
       canvas = tk.Canvas(scroll_container, bg=bg_color, highlightthickness=0)
       scrollbar = tk.Scrollbar(
           scroll_container, orient="vertical", command=canvas.yview)
       scrollable_frame = tk.Frame(canvas, bg=bg_color)
       canvas_window_id = canvas.create_window(
           (0, 0), window=scrollable_frame, anchor="nw")
       scrollable_frame.bind(
           "<Configure>",
           lambda e: canvas.configure(
               scrollregion=canvas.bbox("all")
           )
       )
       def _on_canvas_configure(event):
           canvas.itemconfigure(canvas_window_id, width=event.width)
           canvas.configure(scrollregion=canvas.bbox("all"))
       canvas.bind("<Configure>", _on_canvas_configure)
       canvas.configure(yscrollcommand=scrollbar.set)
       scrollbar.pack(side="right", fill="y")
       canvas.pack(side="left", fill="both", expand=True)
       return scrollable_frame

   def main_menu(self):
       self.clear_widgets() 
       self.draw_gradient_background(
           start_color=self.frame_bg_dark, end_color="#2a5298")
       main_content_frame = tk.Frame(self.root, bg="white")
       main_content_frame.place(
           relx=0.5, rely=0.5, anchor="center", relwidth=0.6, relheight=0.7)
       tk.Label(main_content_frame, text="Quiz Pool App",
                font=self.font_title, bg="white", fg="black").pack(pady=(10, 20))
       tk.Label(main_content_frame, text="Select Role:",
                font=self.font_subtitle, bg="white", fg="black").pack(pady=(0, 20))
       self.styled_button("Teacher", self.teacher_login, bg=self.btn_bg_teacher,
                          parent=main_content_frame).pack(pady=10, ipady=8)
       self.styled_button("Student", self.prompt_student_details_window, bg=self.btn_bg_student,
                          parent=main_content_frame).pack(pady=10, ipady=8)
       self.styled_button("Exit", self.root.quit, bg=self.btn_bg_danger,
                          parent=main_content_frame).pack(pady=10, ipady=8)

   def teacher_login(self):
       password = simpledialog.askstring(
           "Teacher Login", "Enter password:", show='*', parent=self.root)
       if password == self.TEACHER_PASSWORD:
           self.teacher_panel()
       elif password is not None:
           messagebox.showerror(
               "Error", "Incorrect password", parent=self.root)

   def teacher_panel(self):
       self.clear_widgets()
       self.draw_gradient_background(
           start_color=self.frame_bg_dark, end_color="#2a5298")
       main_content_frame = tk.Frame(self.root, bg=self.frame_bg_dark)
       main_content_frame.pack(fill="both", expand=True)
       tk.Label(main_content_frame, text="Teacher Panel", fg="white",
                font=self.font_title, bg=self.frame_bg_dark).pack(pady=20)
       scrollable_frame = self.create_scrollable_area(
           main_content_frame, bg_color=self.frame_bg_dark, padx=0, pady=0)
       self.styled_button("Create New Quiz", self.create_quiz_prompt, bg=self.btn_bg_teacher,
                          parent=scrollable_frame).pack(pady=10, ipady=7)
       self.styled_button("Manage Existing Quizzes", self.manage_quizzes_panel,
                          bg=self.btn_bg_student, parent=scrollable_frame).pack(pady=10, ipady=7)
       self.styled_button("Back to Main Menu", self.main_menu, bg=self.btn_bg_neutral,
                          parent=scrollable_frame).pack(pady=20, ipady=7)

   # --- SQLite Change: Using DB functions ---
   def create_quiz_prompt(self):
       subject = simpledialog.askstring(
           "Create Quiz", "Enter quiz subject:", parent=self.root)
       if not subject:
           return
       self.load_quiz_data() 
       
       if subject in self.quiz_data:
           if not messagebox.askyesno("Overwrite Quiz", f"Quiz '{subject}' already exists in the database. Overwrite it (delete all questions)?", parent=self.root):
               return
           else:
               database.delete_quiz_by_subject(subject)
               self.load_quiz_data()
               messagebox.showinfo(
                   "Success", f"Quiz '{subject}' overwritten. You can now add new questions.", parent=self.root)
       else:
           messagebox.showinfo(
               "Success", f"Quiz '{subject}' created. Now you can add questions.", parent=self.root)
       self.edit_quiz_details(subject)

   def manage_quizzes_panel(self):
       self.clear_widgets()
       self.load_quiz_data() # Ensure data is fresh
       self.draw_gradient_background(
           start_color=self.frame_bg_dark, end_color="#2a5298")
       main_content_frame = tk.Frame(self.root, bg=self.frame_bg_dark)
       main_content_frame.pack(fill="both", expand=True)
       tk.Label(main_content_frame, text="Manage Quizzes",
                font=self.font_title, bg=self.frame_bg_dark, fg="white").pack(pady=20)
       if not self.quiz_data:
           tk.Label(main_content_frame, text="No quizzes available.",
                    font=self.font_label, bg=self.frame_bg_dark, fg="white").pack(pady=30)
       else:
           scrollable_frame = self.create_scrollable_area(
               main_content_frame, bg_color=self.frame_bg_light)
           for subject in self.quiz_data:
               quiz_item_frame = tk.Frame(
                   scrollable_frame, bg="#e0e0e0", bd=1, relief="solid", padx=5, pady=5)
               quiz_item_frame.pack(fill="x", pady=5)
               tk.Label(quiz_item_frame, text=f"{subject} ({len(self.quiz_data[subject])} Qs)", font=self.font_label, bg="#e0e0e0").pack(
                   side="left", padx=10, fill="x", expand=True)
               self.styled_button("Edit", lambda s=subject: self.edit_quiz_details(
                   s), bg="#0056b3", width=8, parent=quiz_item_frame, ipady=3).pack(side="left", padx=5)
               self.styled_button("Delete", lambda s=subject: self.confirm_delete_quiz(
                   s), bg="#c82333", width=8, parent=quiz_item_frame, ipady=3).pack(side="left", padx=5)
       self.styled_button("Back to Teacher Panel", self.teacher_panel,
                          bg=self.btn_bg_neutral, parent=main_content_frame).pack(pady=20, ipady=7)

   # --- SQLite Change: Pass db_id, unpack 4 values ---
   def edit_quiz_details(self, subject):
       self.clear_widgets()
       self.load_quiz_data()
       self.draw_gradient_background(
           start_color=self.frame_bg_dark, end_color="#2a5298")
       main_content_frame = tk.Frame(self.root, bg=self.frame_bg_dark)
       main_content_frame.pack(fill="both", expand=True)
       tk.Label(main_content_frame, text=f"Editing Quiz: {subject}",
                fg="white", font=self.font_title, bg=self.frame_bg_dark).pack(pady=20)
       scrollable_frame = self.create_scrollable_area(
           main_content_frame, bg_color=self.frame_bg_light)
       questions = self.quiz_data.get(subject, [])
       if not questions:
           tk.Label(scrollable_frame, text="No questions in this quiz. Add one!",
                    fg="black", font=self.font_label, bg=self.frame_bg_light).pack(pady=30)
       else:
           for idx, (db_id, q_text, options, correct) in enumerate(questions): # 4 values unpacked
               question_frame = tk.Frame(
                   scrollable_frame, bg="#e0e0e0", bd=1, relief="solid", padx=5, pady=5)
               question_frame.pack(fill="x", pady=5)
               tk.Label(question_frame, text=f"Q{idx+1} (ID: {db_id}): {q_text}", font=self.font_label, # Showing ID for debugging
                        bg="#e0e0e0", wraplength=400, justify="left").pack(anchor="w")
               for i, opt in enumerate(options):
                   indicator = " (Correct)" if (i + 1) == correct else ""
                   tk.Label(question_frame, text=f"   {i+1}. {opt}{indicator}", font=(
                       "Segoe UI", 10), bg="#e0e0e0").pack(anchor="w")
               button_frame = tk.Frame(question_frame, bg="#e0e0e0")
               button_frame.pack(pady=5, anchor="e")
               # Passing db_id to edit/delete
               self.styled_button("Edit", lambda s=subject, q_id=db_id: self.edit_question_prompt(
                   s, q_id), bg="#0056b3", width=8, parent=button_frame, ipady=3).pack(side="left", padx=5)
               self.styled_button("Delete", lambda s=subject, q_id=db_id: self.delete_question(
                   s, q_id), bg="#c82333", width=8, parent=button_frame, ipady=3).pack(side="left", padx=5)
       self.styled_button("Add New Question", lambda: self.add_question_window(
           subject), bg=self.btn_bg_student, parent=main_content_frame).pack(pady=10, ipady=7)
       self.styled_button("Back to Manage Quizzes", self.manage_quizzes_panel,
                          bg=self.btn_bg_neutral, parent=main_content_frame).pack(pady=20, ipady=7)

   def _cancel_toplevel_and_refresh_quiz_details(self, toplevel_window, subject):
       toplevel_window.destroy()
       self.edit_quiz_details(subject)

   def add_question_window(self, subject):
       add_window = tk.Toplevel(self.root)
       add_window.title(f"Add Question to {subject}")
       add_window.geometry("500x550")
       add_window.transient(self.root)
       add_window.grab_set()
       
       # ... [Toplevel canvas setup] ...
       add_canvas = tk.Canvas(add_window, highlightthickness=0)
       add_canvas.place(x=0, y=0, relwidth=1, relheight=1)
       add_window.update_idletasks()
       toplevel_height = add_window.winfo_height()
       toplevel_width = add_window.winfo_width()
       r1, g1, b1 = self.root.winfo_rgb(self.frame_bg_dark)
       r2, g2, b2 = self.root.winfo_rgb("#2a5298")
       r1, g1, b1 = r1/256, g1/256, b1/256
       r2, g2, b2 = r2/256, g2/256, b2/256
       for i in range(toplevel_height):
           nr = int(r1 + (r2 - r1) * (i / toplevel_height))
           ng = int(g1 + (g2 - g1) * (i / toplevel_height))
           nb = int(b1 + (b2 - b1) * (i / toplevel_height))
           color = f'#{nr:02x}{ng:02x}{nb:02x}'
           add_canvas.create_line(0, i, toplevel_width, i, fill=color)

       content_frame = tk.Frame(
           add_window, bg=self.frame_bg_light, padx=20, pady=20)
       content_frame.place(relx=0.5, rely=0.5,
                           anchor="center", relwidth=0.9, relheight=0.9)
       
       tk.Label(content_frame, text="Question:", font=self.font_label,
                bg=self.frame_bg_light).pack(pady=5, anchor="w")
       question_entry = tk.Entry(
           content_frame, width=50, font=self.font_label)
       question_entry.pack(pady=5, fill="x")

       option_entries = []
       for i in range(4):
           tk.Label(content_frame, text=f"Option {i+1}:", font=self.font_label,
                    bg=self.frame_bg_light).pack(pady=2, anchor="w")
           opt_entry = tk.Entry(content_frame, width=50, font=self.font_label)
           opt_entry.pack(pady=2, fill="x")
           option_entries.append(opt_entry)

       tk.Label(content_frame, text="Correct Option Number (1-4):",
                font=self.font_label, bg=self.frame_bg_light).pack(pady=5, anchor="w")
       correct_option_var = tk.IntVar()
       correct_option_var.set(1)

       radio_frame = tk.Frame(content_frame, bg=self.frame_bg_light)
       radio_frame.pack(pady=5)
       for i in range(1, 5):
           tk.Radiobutton(radio_frame, text=str(i), variable=correct_option_var,
                          value=i, font=self.font_label, bg=self.frame_bg_light,
                          activebackground=self.frame_bg_light).pack(side="left", padx=10)

       # --- SQLite Change: Save to DB ---
       def save_and_close():
           q_text = question_entry.get().strip()
           options = [opt_entry.get().strip() for opt_entry in option_entries]
           correct = correct_option_var.get()
           if not q_text:
               messagebox.showwarning(
                   "Input Error", "Question cannot be empty.", parent=add_window)
               return
           if any(not opt for opt in options):
               messagebox.showwarning(
                   "Input Error", "All options must be filled.", parent=add_window)
               return
           if len(set(options)) != len(options):
               messagebox.showwarning(
                   "Input Error", "Options must be unique.", parent=add_window)
               return

           if database.save_quiz_question(subject, q_text, options, correct):
               messagebox.showinfo(
                   "Success", "Question added successfully!", parent=add_window)
               add_window.destroy()
               self.edit_quiz_details(subject)

       self.styled_button("Add Question", save_and_close, bg=self.btn_bg_student,
                          parent=content_frame).pack(pady=10)
       self.styled_button("Cancel", lambda: self._cancel_toplevel_and_refresh_quiz_details(add_window, subject),
                          bg=self.btn_bg_danger, parent=content_frame).pack(pady=5)
       self.root.wait_window(add_window)

   # --- SQLite Change: Load data by q_id ---
   def edit_question_prompt(self, subject, q_id):
       question_data = database.load_question_by_id(q_id) 
       
       if not question_data:
            messagebox.showerror("Error", "Could not load question data.", parent=self.root)
            self.edit_quiz_details(subject)
            return

       current_question, current_options, current_correct, _ = question_data

       edit_window = tk.Toplevel(self.root)
       edit_window.title(f"Edit Question (ID: {q_id})")
       edit_window.geometry("500x550")
       edit_window.transient(self.root)
       edit_window.grab_set()

       # ... [Toplevel canvas setup] ...
       edit_canvas = tk.Canvas(edit_window, highlightthickness=0)
       edit_canvas.place(x=0, y=0, relwidth=1, relheight=1)
       edit_window.update_idletasks()
       toplevel_height = edit_window.winfo_height()
       toplevel_width = edit_window.winfo_width()
       r1, g1, b1 = self.root.winfo_rgb(self.frame_bg_dark)
       r2, g2, b2 = self.root.winfo_rgb("#2a5298")
       r1, g1, b1 = r1/256, g1/256, b1/256
       r2, g2, b2 = r2/256, g2/256, b2/256
       for i in range(toplevel_height):
           nr = int(r1 + (r2 - r1) * (i / toplevel_height))
           ng = int(g1 + (g2 - g1) * (i / toplevel_height))
           nb = int(b1 + (b2 - b1) * (i / toplevel_height))
           color = f'#{nr:02x}{ng:02x}{nb:02x}'
           edit_canvas.create_line(0, i, toplevel_width, i, fill=color)


       content_frame = tk.Frame(
           edit_window, bg=self.frame_bg_light, padx=20, pady=20)
       content_frame.place(relx=0.5, rely=0.5,
                           anchor="center", relwidth=0.9, relheight=0.9)

       tk.Label(content_frame, text="Question:", font=self.font_label,
                bg=self.frame_bg_light).pack(pady=5, anchor="w")
       question_entry = tk.Entry(
           content_frame, width=50, font=self.font_label)
       question_entry.insert(0, current_question)
       question_entry.pack(pady=5, fill="x")

       option_entries = []
       for i in range(4):
           tk.Label(content_frame, text=f"Option {i+1}:", font=self.font_label,
                    bg=self.frame_bg_light).pack(pady=2, anchor="w")
           opt_entry = tk.Entry(content_frame, width=50, font=self.font_label)
           opt_entry.insert(0, current_options[i])
           opt_entry.pack(pady=2, fill="x")
           option_entries.append(opt_entry)

       tk.Label(content_frame, text="Correct Option Number (1-4):",
                font=self.font_label, bg=self.frame_bg_light).pack(pady=5, anchor="w")
       correct_option_var = tk.IntVar()
       correct_option_var.set(current_correct)

       radio_frame = tk.Frame(content_frame, bg=self.frame_bg_light)
       radio_frame.pack(pady=5)
       for i in range(1, 5):
           tk.Radiobutton(radio_frame, text=str(i), variable=correct_option_var,
                          value=i, font=self.font_label, bg=self.frame_bg_light,
                          activebackground=self.frame_bg_light).pack(side="left", padx=10)

       # --- SQLite Change: Update DB with q_id ---
       def save_edit_and_close():
           new_question = question_entry.get().strip()
           new_options = [opt_entry.get().strip()
                          for opt_entry in option_entries]
           new_correct = correct_option_var.get()

           if not new_question:
               messagebox.showwarning(
                   "Input Error", "Question cannot be empty.", parent=edit_window)
               return

           if any(not opt for opt in new_options):
               messagebox.showwarning(
                   "Input Error", "All options must be filled.", parent=edit_window)
               return

           if len(set(new_options)) != len(new_options):
               messagebox.showwarning(
                   "Input Error", "Options must be unique.", parent=edit_window)
               return
           
           if database.save_quiz_question(subject, new_question, new_options, new_correct, q_id=q_id):
               messagebox.showinfo(
                   "Success", "Question updated successfully!", parent=edit_window)
               edit_window.destroy()
               self.edit_quiz_details(subject)

       self.styled_button("Save Changes", save_edit_and_close, bg=self.btn_bg_teacher,
                          parent=content_frame).pack(pady=10)
       self.styled_button("Cancel", lambda: self._cancel_toplevel_and_refresh_quiz_details(edit_window, subject),
                          bg=self.btn_bg_danger, parent=content_frame).pack(pady=5)

       self.root.wait_window(edit_window)

   # --- SQLite Change: Delete by q_id ---
   def delete_question(self, subject, q_id):
       if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete question (ID: {q_id})?", parent=self.root):
           
           if database.delete_question_by_id(q_id):
               messagebox.showinfo(
                   "Deleted", "Question deleted.", parent=self.root)
               self.edit_quiz_details(subject)

   # --- SQLite Change: Delete by subject ---
   def confirm_delete_quiz(self, subject):
       if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete the quiz '{subject}'? This action cannot be undone.", parent=self.root):
           
           if database.delete_quiz_by_subject(subject):
               messagebox.showinfo(
                   "Deleted", f"Quiz '{subject}' deleted.", parent=self.root)
               self.manage_quizzes_panel()

   def prompt_student_details_window(self):
       details_window = tk.Toplevel(self.root)
       details_window.title("Enter Student Details")
       details_window.geometry("500x550")
       details_window.transient(self.root)
       details_window.grab_set()
       # ... [Student details form logic (unchanged)] ...
       details_canvas = tk.Canvas(details_window, highlightthickness=0)
       details_canvas.place(x=0, y=0, relwidth=1, relheight=1)
       details_window.update_idletasks()
       toplevel_height = details_window.winfo_height()
       toplevel_width = details_window.winfo_width()
       r1, g1, b1 = self.root.winfo_rgb(self.frame_bg_dark)
       r2, g2, b2 = self.root.winfo_rgb("#2a5298")
       r1, g1, b1 = r1/256, g1/256, b1/256
       r2, g2, b2 = r2/256, g2/256, b2/256
       for i in range(toplevel_height):
           nr = int(r1 + (r2 - r1) * (i / toplevel_height))
           ng = int(g1 + (g2 - g1) * (i / toplevel_height))
           nb = int(b1 + (b2 - b1) * (i / toplevel_height))
           color = f'#{nr:02x}{ng:02x}{nb:02x}'
           details_canvas.create_line(0, i, toplevel_width, i, fill=color)
       content_frame = tk.Frame(
           details_window, bg=self.frame_bg_light, padx=20, pady=20)
       content_frame.place(relx=0.5, rely=0.5,
                           anchor="center", relwidth=0.9, relheight=0.9)
       tk.Label(content_frame, text="Name:", font=self.font_label,
                bg=self.frame_bg_light).pack(pady=5, anchor="w")
       name_entry = tk.Entry(content_frame, width=40, font=self.font_label)
       name_entry.insert(0, self.student_name)
       name_entry.pack(pady=2, fill="x")
       tk.Label(content_frame, text="ID:", font=self.font_label,
                bg=self.frame_bg_light).pack(pady=5, anchor="w")
       id_entry = tk.Entry(content_frame, width=40, font=self.font_label)
       id_entry.insert(0, self.student_id)
       id_entry.pack(pady=2, fill="x")
       tk.Label(content_frame, text="Section:", font=self.font_label,
                bg=self.frame_bg_light).pack(pady=5, anchor="w")
       section_entry = tk.Entry(content_frame, width=40, font=self.font_label)
       section_entry.insert(0, self.student_section)
       section_entry.pack(pady=2, fill="x")
       tk.Label(content_frame, text="Intake:", font=self.font_label,
                bg=self.frame_bg_light).pack(pady=5, anchor="w")
       intake_entry = tk.Entry(content_frame, width=40, font=self.font_label)
       intake_entry.insert(0, self.student_intake)
       intake_entry.pack(pady=2, fill="x")
       tk.Label(content_frame, text="University:", font=self.font_label,
                bg=self.frame_bg_light).pack(pady=5, anchor="w")
       university_entry = tk.Entry(
           content_frame, width=40, font=self.font_label)
       university_entry.insert(0, self.student_university)
       university_entry.pack(pady=2, fill="x")
       def save_details_and_proceed():
           name = name_entry.get().strip()
           student_id = id_entry.get().strip()
           section = section_entry.get().strip()
           intake = intake_entry.get().strip()
           university = university_entry.get().strip()
           if not all([name, student_id, section, intake, university]):
               messagebox.showwarning(
                   "Input Error", "All fields must be filled.", parent=details_window)
               return
           self.student_name = name
           self.student_id = student_id
           self.student_section = section
           self.student_intake = intake
           self.student_university = university
           details_window.destroy()
           self.student_panel()
       def cancel_details_and_return():
           details_window.destroy()
           self.main_menu()
       self.styled_button("Proceed", save_details_and_proceed, bg=self.btn_bg_student,
                          parent=content_frame).pack(pady=15)
       self.styled_button("Cancel", cancel_details_and_return, bg=self.btn_bg_danger,
                          parent=content_frame).pack(pady=5)
       self.root.wait_window(details_window)

   def student_panel(self):
       self.clear_widgets()
       self.load_quiz_data() # Ensure data is fresh
       # ... [Student panel logic (unchanged)] ...
       self.draw_gradient_background(
           start_color=self.frame_bg_dark, end_color="#2a5298")
       main_content_frame = tk.Frame(self.root, bg=self.frame_bg_dark)
       main_content_frame.pack(fill="both", expand=True)
       tk.Label(main_content_frame, text=f"Welcome, {self.student_name}!",
                font=self.font_subtitle, bg=self.frame_bg_dark, fg="white").pack(pady=(10, 5))
       tk.Label(main_content_frame, text=f"ID: {self.student_id} | Section: {self.student_section} | Intake: {self.student_intake}",
                font=self.font_label, bg=self.frame_bg_dark, fg="white").pack(pady=(0, 5))
       tk.Label(main_content_frame, text=f"University: {self.student_university}",
                font=self.font_label, bg=self.frame_bg_dark, fg="white").pack(pady=(0, 20))
       tk.Label(main_content_frame, text="Select Quiz Subject",
                font=self.font_title, bg=self.frame_bg_dark, fg="white").pack(pady=(0, 20))
       if not self.quiz_data:
           tk.Label(main_content_frame, text="No quizzes available.",
                    font=self.font_label, bg=self.frame_bg_dark, fg="white").pack(pady=30)
           self.styled_button("Back", self.main_menu, bg=self.btn_bg_neutral,
                              parent=main_content_frame).pack(pady=20, ipady=7)
           return
       scrollable_frame = self.create_scrollable_area(
           main_content_frame, bg_color=self.frame_bg_light)
       for subject in self.quiz_data:
           self.styled_button(subject, lambda s=subject: self.take_quiz(
               s), bg=self.btn_bg_student, parent=scrollable_frame).pack(pady=5, ipady=6)
       self.styled_button("Back", self.main_menu, bg=self.btn_bg_neutral,
                          parent=main_content_frame).pack(pady=20, ipady=7)

   def take_quiz(self, subject):
       self.clear_widgets()
       self.draw_gradient_background(
           start_color=self.frame_bg_dark, end_color="#2a5298")
       self.current_subject = subject
       self.student_answers = []
       self.start_time = time.time()
       questions_list = self.quiz_data.get(subject, [])
       main_quiz_frame = tk.Frame(self.root, bg=self.frame_bg_dark)
       main_quiz_frame.pack(fill="both", expand=True)
       self.time_label = tk.Label(main_quiz_frame, text="", font=(
           "Segoe UI", 14), bg=self.frame_bg_dark, fg="white")
       self.time_label.pack(pady=5)
       self.update_timer()
       self.answer_vars = []
       quiz_content_frame = self.create_scrollable_area(
           main_quiz_frame, bg_color=self.frame_bg_light, padx=10, pady=10)
       for idx, (db_id, q, options, correct) in enumerate(questions_list):
           tk.Label(quiz_content_frame, text=f"Q{idx + 1}: {q}", font=self.font_label,
                    bg=self.frame_bg_light, wraplength=500, justify="left").pack(pady=8, anchor="w")
           var = tk.IntVar()
           self.answer_vars.append(var)
           for i, opt in enumerate(options):
               tk.Radiobutton(quiz_content_frame, text=opt, variable=var, value=i + 1,
                              bg=self.frame_bg_light, anchor="w", justify="left",
                              font=("Segoe UI", 11), activebackground=self.frame_bg_light,
                              cursor="hand2").pack(anchor="w", padx=20)
       self.styled_button("Submit Quiz", self.submit_quiz, bg=self.btn_bg_teacher,
                          parent=quiz_content_frame).pack(pady=15, ipady=8)

   def submit_quiz(self):
       score = 0
       total = len(self.quiz_data[self.current_subject])
       incorrect_questions_details = []
       questions_list = self.quiz_data.get(self.current_subject, [])
       for i, (db_id, q, options, correct) in enumerate(questions_list):
           student_choice = self.answer_vars[i].get()
           if student_choice == correct:
               score += 1
           else:
               selected_option_text = options[student_choice -
                                              1] if student_choice else "No answer selected"
               correct_option_text = options[correct - 1]
               incorrect_questions_details.append({
                   "question": q,
                   "your_answer": selected_option_text,
                   "correct_answer": correct_option_text
               })
       end_time = time.time()
       elapsed = round(end_time - self.start_time)
       if hasattr(self, 'timer_job'):
           self.root.after_cancel(self.timer_job)
           del self.timer_job
       messagebox.showinfo(
           "Quiz Completed", f"Score: {score}/{total}\nTime Taken: {elapsed} seconds", parent=self.root)
       self.clear_widgets()
       self.draw_gradient_background(
           start_color=self.frame_bg_dark, end_color="#2a5298")
       # ... [Result display logic (unchanged)] ...
       main_result_frame = tk.Frame(self.root, bg=self.frame_bg_dark)
       main_result_frame.pack(fill="both", expand=True)
       tk.Label(main_result_frame, text="Quiz Results",
                font=self.font_title, bg=self.frame_bg_dark, fg="white").pack(pady=20)
       tk.Label(main_result_frame, text=f"Your Score: {score}/{total}",
                font=self.font_subtitle, bg=self.frame_bg_dark, fg="white").pack(pady=5)
       tk.Label(main_result_frame, text=f"Time Taken: {elapsed} seconds",
                font=self.font_subtitle, bg=self.frame_bg_dark, fg="white").pack(pady=5)
       if incorrect_questions_details:
           tk.Label(main_result_frame, text="Review Incorrect Answers:",
                    font=self.font_label, bg=self.frame_bg_dark, fg="white").pack(pady=10)
           incorrect_answers_scroll_frame = self.create_scrollable_area(
               main_result_frame, bg_color=self.frame_bg_light)
           for detail in incorrect_questions_details:
               tk.Label(incorrect_answers_scroll_frame, text=f"Q: {detail['question']}", font=self.font_label,
                        bg=self.frame_bg_light, wraplength=500, justify="left").pack(anchor="w", pady=(5, 0))
               tk.Label(incorrect_answers_scroll_frame, text=f"   Your Answer: {detail['your_answer']}", font=(
                   "Segoe UI", 10), bg=self.frame_bg_light, fg="red").pack(anchor="w")
               tk.Label(incorrect_answers_scroll_frame, text=f"   Correct Answer: {detail['correct_answer']}", font=(
                   "Segoe UI", 10), bg=self.frame_bg_light, fg="green").pack(anchor="w")
               tk.Label(incorrect_answers_scroll_frame, text="---",
                        bg=self.frame_bg_light).pack(pady=(0, 5))
       else:
           tk.Label(main_result_frame, text="Congratulations! All answers were correct.",
                    font=self.font_label, bg=self.frame_bg_dark, fg="white").pack(pady=20)
       self.styled_button("Download Result PDF", lambda: self.download_result_pdf(
           score, total, elapsed, incorrect_questions_details,
           self.student_name, self.student_id, self.student_section, self.student_intake, self.student_university),
           bg=self.btn_bg_teacher, parent=main_result_frame).pack(pady=15, ipady=8)
       self.styled_button("Back to Main Menu", self.main_menu,
                          bg=self.btn_bg_neutral, parent=main_result_frame).pack(pady=10, ipady=8)

   def download_result_pdf(self, score, total, elapsed, incorrect_details, student_name, student_id, student_section, student_intake, student_university):
       # ... [PDF generation logic (unchanged)] ...
       filepath = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")],
                                               title="Save Quiz Result PDF", parent=self.root)
       if not filepath:
           return
       try:
           c = canvas.Canvas(filepath, pagesize=letter)
           width, height = letter
           margin_x = 50
           margin_y_top = height - 50
           line_height = 16
           section_spacing = 25
           styles = getSampleStyleSheet()
           styles.add(ParagraphStyle(name='TitleStyle',
                                     fontName='Helvetica-Bold',
                                     fontSize=28,
                                     leading=32,
                                     alignment=TA_CENTER,
                                     textColor=blue))
           styles.add(ParagraphStyle(name='SubtitleStyle',
                                     fontName='Helvetica-Bold',
                                     fontSize=16,
                                     leading=20,
                                     spaceAfter=10,
                                     textColor=darkblue))
           styles.add(ParagraphStyle(name='NormalStyle',
                                     fontName='Helvetica',
                                     fontSize=12,
                                     leading=15,
                                     textColor=black))
           styles.add(ParagraphStyle(name='QuestionStyle',
                                     fontName='Helvetica-Bold',
                                     fontSize=11,
                                     leading=14,
                                     spaceBefore=10,
                                     textColor=black))
           styles.add(ParagraphStyle(name='YourAnswerStyle',
                                     fontName='Helvetica',
                                     fontSize=10,
                                     leading=12,
                                     leftIndent=15,
                                     textColor=red))
           styles.add(ParagraphStyle(name='CorrectAnswerStyle',
                                     fontName='Helvetica',
                                     fontSize=10,
                                     leading=12,
                                     leftIndent=15,
                                     textColor=green))
           c.setFillColor(lightgrey)
           c.rect(0, height - 70, width, 70, fill=1)
           c.setFillColor(blue)
           title_p = Paragraph("Quiz Result Report", styles['TitleStyle'])
           title_p_width, title_p_height = title_p.wrapOn(
               c, width - 2 * margin_x, height)
           title_p.drawOn(c, (width - title_p_width) / 2,
                          height - 50 - title_p_height/2)
           y_position = height - 90
           c.setFont("Helvetica-Bold", 14)
           c.drawString(margin_x, y_position, "Student Information:")
           y_position -= section_spacing
           c.setFont("Helvetica", 12)
           student_info = [
               f"<b>Name:</b> {student_name}",
               f"<b>ID:</b> {student_id}",
               f"<b>Section:</b> {student_section}",
               f"<b>Intake:</b> {student_intake}",
               f"<b>University:</b> {student_university}"
           ]
           for line in student_info:
               p = Paragraph(line, styles['NormalStyle'])
               p.wrapOn(c, width - 2 * margin_x, height)
               p.drawOn(c, margin_x, y_position)
               y_position -= line_height
           y_position -= section_spacing
           c.setFont("Helvetica-Bold", 14)
           c.drawString(margin_x, y_position, "Quiz Summary:")
           y_position -= section_spacing
           c.setFont("Helvetica", 12)
           quiz_summary_info = [
               f"<b>Subject:</b> {self.current_subject}",
               f"<b>Score:</b> {score}/{total}",
               f"<b>Time Taken:</b> {elapsed} seconds"
           ]
           for line in quiz_summary_info:
               p = Paragraph(line, styles['NormalStyle'])
               p.wrapOn(c, width - 2 * margin_x, height)
               p.drawOn(c, margin_x, y_position)
               y_position -= line_height
           if incorrect_details:
               y_position -= section_spacing
               c.setFont("Helvetica-Bold", 14)
               c.drawString(margin_x, y_position, "Incorrect Answers Review:")
               y_position -= section_spacing / 2
               for i, detail in enumerate(incorrect_details):
                   required_space = (3 * line_height) + 15
                   if y_position < (margin_x + required_space):
                       c.showPage()
                       y_position = height - 50
                       c.setFont("Helvetica-Bold", 14)
                       c.drawString(margin_x, y_position,
                                    "Incorrect Answers Review (Cont.):")
                       y_position -= section_spacing / 2
                       c.setFont("Helvetica", 10)
                   q_p = Paragraph(
                       f"Q: {detail['question']}", styles['QuestionStyle'])
                   q_p.wrapOn(c, width - 2 * margin_x - 10, height)
                   q_p.drawOn(c, margin_x + 10, y_position - q_p.height)
                   y_position -= q_p.height + 5
                   your_answer_p = Paragraph(
                       f"Your Answer: {detail['your_answer']}", styles['YourAnswerStyle'])
                   your_answer_p.wrapOn(c, width - 2 * margin_x - 20, height)
                   your_answer_p.drawOn(
                       c, margin_x + 20, y_position - your_answer_p.height)
                   y_position -= your_answer_p.height + 3
                   correct_answer_p = Paragraph(
                       f"Correct Answer: {detail['correct_answer']}", styles['CorrectAnswerStyle'])
                   correct_answer_p.wrapOn(
                       c, width - 2 * margin_x - 20, height)
                   correct_answer_p.drawOn(
                       c, margin_x + 20, y_position - correct_answer_p.height)
                   y_position -= correct_answer_p.height + 10
           else:
               y_position -= section_spacing
               c.setFont("Helvetica", 12)
               c.drawString(margin_x, y_position,
                            "Congratulations! All answers were correct.")
           c.setFont("Helvetica-Oblique", 9)
           c.setFillColor(darkblue)
           c.drawCentredString(
               width / 2.0, 30, f"Generated by Quiz Pool App on {time.strftime('%Y-%m-%d %H:%M:%S')}")
           c.setFillColor(black)
           c.save()
           messagebox.showinfo(
               "PDF Saved", f"Quiz result saved to {filepath}", parent=self.root)
       except Exception as e:
           messagebox.showerror(
               "PDF Error", f"Failed to generate PDF: {e}", parent=self.root)

   def update_timer(self):
       elapsed = round(time.time() - self.start_time)
       self.time_label.config(text=f"Time Elapsed: {elapsed} seconds")
       self.timer_job = self.root.after(1000, self.update_timer)

   # --- SQLite Change: Replaced JSON load with DB load, removed JSON save ---
   def load_quiz_data(self):
       """Loads quiz data from the SQLite database."""
       self.quiz_data = database.load_quiz_data()