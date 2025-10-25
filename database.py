import sqlite3
from tkinter import messagebox
import os

# *** সংশোধিত: রিলেটিভ পাথ (Relative Path) ব্যবহার করা হলো ***
# এটি 'QUIZ-POOL-APP' ফোল্ডারের মধ্যেই quiz_pool.db ফাইলটি খুঁজবে বা তৈরি করবে।
DATABASE_NAME = "quiz_pool.db" 

def connect_db():
    """SQLite ডেটাবেসের সাথে সংযোগ স্থাপন করে।"""
    conn = None
    try:
        # SQLite ফাইলটি কানেক্ট করবে
        conn = sqlite3.connect(DATABASE_NAME)
        return conn
    except sqlite3.Error as e:
        # যদি কানেকশন ব্যর্থ হয়, তবে Tkinter উইন্ডোতে ত্রুটি দেখাবে
        messagebox.showerror("Database Error", f"Error connecting to database: {e}")
        return None

def initialize_db():
    """quiz_questions টেবিল না থাকলে তা তৈরি করে এবং ফাইল সেভ নিশ্চিত করে।"""
    conn = connect_db()
    if conn is not None:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject TEXT NOT NULL,
                    question TEXT NOT NULL,
                    option1 TEXT,
                    option2 TEXT,
                    option3 TEXT,
                    option4 TEXT,
                    correct_option INTEGER NOT NULL
                )
            """)
            # নিশ্চিত করে ফাইলটি ডিস্কে সেভ হবে
            conn.commit() 
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Error initializing database: {e}")
        finally:
            conn.close()

def load_quiz_data():
    """ডেটাবেস থেকে সব কুইজের ডেটা লোড করে। (db_id সহ ৪টি ভ্যালু ফেরত দেবে)"""
    initialize_db() 
    conn = connect_db()
    quiz_data = {}
    if conn is not None:
        try:
            cursor = conn.cursor()
            # ID (row[0]) সহ ৪টি ভ্যালু আনছে (ValueError ফিক্স করা আছে)
            cursor.execute("SELECT id, subject, question, option1, option2, option3, option4, correct_option FROM quiz_questions ORDER BY subject, id")
            rows = cursor.fetchall()

            for row in rows:
                db_id = row[0] 
                subject = row[1]
                question = row[2]
                options = list(row[3:7])  
                correct = row[7] 

                if subject not in quiz_data:
                    quiz_data[subject] = []
                
                quiz_data[subject].append((db_id, question, options, correct))
                
        except sqlite3.Error as e:
            messagebox.showerror("Database Load Error", f"Error loading quiz data: {e}")
        finally:
            conn.close()
    
    return quiz_data

def save_quiz_question(subject, question, options, correct_option, q_id=None):
    """একটি নতুন প্রশ্ন সেভ করে বা বিদ্যমান প্রশ্ন আপডেট করে।"""
    conn = connect_db()
    if conn is not None:
        try:
            cursor = conn.cursor()
            if q_id is not None:
                # প্রশ্ন আপডেট
                cursor.execute("""
                    UPDATE quiz_questions 
                    SET subject=?, question=?, option1=?, option2=?, option3=?, option4=?, correct_option=? 
                    WHERE id=?
                """, (subject, question, options[0], options[1], options[2], options[3], correct_option, q_id))
            else:
                # নতুন প্রশ্ন যুক্ত করা
                cursor.execute("""
                    INSERT INTO quiz_questions (subject, question, option1, option2, option3, option4, correct_option) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (subject, question, options[0], options[1], options[2], options[3], correct_option))
            
            conn.commit()
            return True
        except sqlite3.Error as e:
            messagebox.showerror("Database Save Error", f"Error saving question: {e}")
            return False
        finally:
            conn.close()
    return False

def delete_quiz_by_subject(subject):
    """একটি নির্দিষ্ট subject-এর সব প্রশ্ন মুছে ফেলে।"""
    conn = connect_db()
    if conn is not None:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM quiz_questions WHERE subject=?", (subject,))
            conn.commit()
            return True
        except sqlite3.Error as e:
            messagebox.showerror("Database Delete Error", f"Error deleting quiz: {e}")
            return False
        finally:
            conn.close()
    return False

def delete_question_by_id(q_id):
    """ID ব্যবহার করে ডেটাবেস থেকে একটি নির্দিষ্ট প্রশ্ন মুছে ফেলে।"""
    conn = connect_db()
    if conn is not None:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM quiz_questions WHERE id=?", (q_id,))
            conn.commit()
            return True
        except sqlite3.Error as e:
            messagebox.showerror("Database Delete Error", f"Error deleting question: {e}")
            return False
        finally:
            conn.close()
    return False

def load_question_by_id(q_id):
    """এডিটিংয়ের জন্য ID ব্যবহার করে একটি মাত্র প্রশ্ন লোড করে।"""
    conn = connect_db()
    question_data = None
    if conn is not None:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT question, option1, option2, option3, option4, correct_option, subject FROM quiz_questions WHERE id=?", (q_id,))
            row = cursor.fetchone()
            if row:
                 # Returns (q_text, [opt1, opt2, opt3, opt4], correct_num, subject)
                 question_data = (row[0], list(row[1:5]), row[5], row[6]) 
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Error loading question: {e}")
        finally:
            conn.close()
    return question_data