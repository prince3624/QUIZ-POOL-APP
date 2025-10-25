import time
from tkinter import filedialog, messagebox
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import black, red, green, blue, darkblue, lightgrey
from reportlab.platypus import Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER


def download_result_pdf(root, subject, score, total, elapsed, incorrect_details, 
                        student_name, student_id, student_section, student_intake, student_university):
    """
    Quiz-এর ফলাফলের একটি PDF রিপোর্ট তৈরি করে এবং সেভ করে।
    """
    filepath = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")],
                                            title="Save Quiz Result PDF", parent=root)
    if not filepath:
        return

    try:
        c = canvas.Canvas(filepath, pagesize=letter)
        width, height = letter
        margin_x = 50
        line_height = 16
        section_spacing = 25

        # --- PDF Styles ---
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(name='TitleStyle', fontName='Helvetica-Bold', fontSize=28, leading=32, alignment=TA_CENTER, textColor=blue))
        styles.add(ParagraphStyle(name='NormalStyle', fontName='Helvetica', fontSize=12, leading=15, textColor=black))
        styles.add(ParagraphStyle(name='QuestionStyle', fontName='Helvetica-Bold', fontSize=11, leading=14, spaceBefore=10, textColor=black))
        styles.add(ParagraphStyle(name='YourAnswerStyle', fontName='Helvetica', fontSize=10, leading=12, leftIndent=15, textColor=red))
        styles.add(ParagraphStyle(name='CorrectAnswerStyle', fontName='Helvetica', fontSize=10, leading=12, leftIndent=15, textColor=green))

        # --- Page Header (Title Bar) ---
        c.setFillColor(lightgrey)
        c.rect(0, height - 70, width, 70, fill=1)
        c.setFillColor(blue)

        title_p = Paragraph("Quiz Result Report", styles['TitleStyle'])
        title_p_width, title_p_height = title_p.wrapOn(c, width - 2 * margin_x, height)
        title_p.drawOn(c, (width - title_p_width) / 2, height - 50 - title_p_height/2)

        # --- Student Information Section ---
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

        # --- Quiz Summary Section ---
        y_position -= section_spacing
        c.setFont("Helvetica-Bold", 14)
        c.drawString(margin_x, y_position, "Quiz Summary:")
        y_position -= section_spacing

        c.setFont("Helvetica", 12)
        quiz_summary_info = [
            f"<b>Subject:</b> {subject}",
            f"<b>Score:</b> {score}/{total}",
            f"<b>Time Taken:</b> {elapsed} seconds"
        ]
        for line in quiz_summary_info:
            p = Paragraph(line, styles['NormalStyle'])
            p.wrapOn(c, width - 2 * margin_x, height)
            p.drawOn(c, margin_x, y_position)
            y_position -= line_height

        # --- Incorrect Answers Review Section ---
        if incorrect_details:
            y_position -= section_spacing
            c.setFont("Helvetica-Bold", 14)
            c.drawString(margin_x, y_position, "Incorrect Answers Review:")
            y_position -= section_spacing / 2

            for detail in incorrect_details:
                required_space = (3 * line_height) + 15
                if y_position < (margin_x + required_space):
                    c.showPage()
                    y_position = height - 50
                    c.setFont("Helvetica-Bold", 14)
                    c.drawString(margin_x, y_position, "Incorrect Answers Review (Cont.):")
                    y_position -= section_spacing / 2
                    c.setFont("Helvetica", 10)

                q_p = Paragraph(f"Q: {detail['question']}", styles['QuestionStyle'])
                q_p.wrapOn(c, width - 2 * margin_x - 10, height)
                q_p.drawOn(c, margin_x + 10, y_position - q_p.height)
                y_position -= q_p.height + 5

                your_answer_p = Paragraph(f"Your Answer: {detail['your_answer']}", styles['YourAnswerStyle'])
                your_answer_p.wrapOn(c, width - 2 * margin_x - 20, height)
                your_answer_p.drawOn(c, margin_x + 20, y_position - your_answer_p.height)
                y_position -= your_answer_p.height + 3

                correct_answer_p = Paragraph(f"Correct Answer: {detail['correct_answer']}", styles['CorrectAnswerStyle'])
                correct_answer_p.wrapOn(c, width - 2 * margin_x - 20, height)
                correct_answer_p.drawOn(c, margin_x + 20, y_position - correct_answer_p.height)
                y_position -= correct_answer_p.height + 10

        else:
            y_position -= section_spacing
            c.setFont("Helvetica", 12)
            c.drawString(margin_x, y_position, "Congratulations! All answers were correct.")

        # --- Footer ---
        c.setFont("Helvetica-Oblique", 9)
        c.setFillColor(darkblue)
        c.drawCentredString(width / 2.0, 30, f"Generated by Quiz Pool App on {time.strftime('%Y-%m-%d %H:%M:%S')}")

        c.save()
        messagebox.showinfo("PDF Saved", f"Quiz result saved to {filepath}", parent=root)
    except Exception as e:
        messagebox.showerror("PDF Error", f"Failed to generate PDF: {e}", parent=root)