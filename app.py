from flask import Flask, render_template, request, redirect, url_for, send_file
from transformers import pipeline
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph
import io
import os

app = Flask(__name__)
generator = pipeline('text-generation', model='gpt2')

# Define letter types and their required fields
LETTER_TYPES = {
    'leave': {
        'name': 'Leave Letter',
        'fields': ['name', 'from_date', 'to_date', 'reason']
    },
    'permission': {
        'name': 'Permission Letter',
        'fields': ['name', 'date', 'purpose', 'time_from', 'time_to']
    },
    'onduty': {
        'name': 'On-duty Letter',
        'fields': ['name', 'date', 'purpose', 'location']
    },
    'request': {
        'name': 'Request Letter',
        'fields': ['name', 'date', 'request_details', 'recipient']
    },
    'complaint': {
        'name': 'Complaint Letter',
        'fields': ['name', 'date', 'complaint_details', 'recipient']
    },
    'recommendation': {
        'name': 'Recommendation Letter',
        'fields': ['name', 'date', 'recommendation_details', 'recipient']
    }
}

@app.route('/')
def home():
    return render_template('index.html', letter_types=LETTER_TYPES)

@app.route('/form/<letter_type>', methods=['GET', 'POST'])
def form(letter_type):
    if letter_type not in LETTER_TYPES:
        return redirect(url_for('home'))

    if request.method == 'POST':
        # Collect form data
        data = {field: request.form.get(field) for field in LETTER_TYPES[letter_type]['fields']}
        # Generate letter
        letter = generate_letter(letter_type, data)
        return render_template('result.html', letter=letter, letter_type=letter_type, letter_name=LETTER_TYPES[letter_type]['name'], data=data)

    return render_template('form.html', letter_type=letter_type, fields=LETTER_TYPES[letter_type]['fields'])

@app.route('/generate_text/<letter_type>', methods=['POST'])
def generate_text(letter_type):
    if letter_type not in LETTER_TYPES:
        return "Invalid letter type", 400
    data = {field: request.form.get(field) for field in LETTER_TYPES[letter_type]['fields']}
    letter = generate_letter(letter_type, data)
    return letter

@app.route('/download/txt/<letter_type>', methods=['POST'])
def download_txt(letter_type):
    if letter_type not in LETTER_TYPES:
        return "Invalid letter type", 400
    data = {field: request.form.get(field) for field in LETTER_TYPES[letter_type]['fields']}
    letter = generate_letter(letter_type, data)

    # Create a BytesIO buffer for the text file
    buffer = BytesIO()
    buffer.write(letter.encode('utf-8'))
    buffer.seek(0)

    filename = f"{letter_type}_letter_{data.get('name', 'user').replace(' ', '_')}.txt"
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype='text/plain')

@app.route('/download/pdf/<letter_type>', methods=['POST'])
def download_pdf(letter_type):
    if letter_type not in LETTER_TYPES:
        return "Invalid letter type", 400
    data = {field: request.form.get(field) for field in LETTER_TYPES[letter_type]['fields']}
    letter = generate_letter(letter_type, data)

    # Create a BytesIO buffer for the PDF
    buffer = BytesIO()

    # Create PDF document
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()

    # Split the letter into paragraphs
    paragraphs = []
    for line in letter.split('\n'):
        if line.strip():
            paragraphs.append(Paragraph(line, styles['Normal']))
        else:
            paragraphs.append(Paragraph('<br/>', styles['Normal']))

    doc.build(paragraphs)
    buffer.seek(0)

    filename = f"{letter_type}_letter_{data.get('name', 'user').replace(' ', '_')}.pdf"
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype='application/pdf')



def generate_letter(letter_type, data):
    templates = {
        'leave': """Dear Sir/Madam,

I am writing this letter to formally request leave from my academic duties. My name is {name}, and I am currently enrolled in the college. Due to {reason}, I require leave from {from_date} to {to_date}.

The reason for this leave is personal and unavoidable. I assure you that I will make up for any missed classes or assignments upon my return. I have informed my professors about this leave and have arranged for any necessary notes or materials to be shared with me.

I kindly request your approval for this leave period. Your understanding and support in this matter are greatly appreciated.

Thanking you in anticipation.

Sincerely,
{name}""",
        'permission': """Dear Sir/Madam,

I am writing to seek your permission for {purpose}. My name is {name}, and I am a student at this institution. The event/activity is scheduled on {date} from {time_from} to {time_to}.

This opportunity will greatly enhance my learning experience and provide valuable insights into the field. I assure you that my participation will not interfere with my academic responsibilities, and I will ensure that all my coursework is completed on time.

I kindly request your permission to attend this event. Your approval would mean a lot to me and contribute significantly to my overall development.

Thanking you.

Sincerely,
{name}""",
        'onduty': """Respected Sir / Madam,

I hope this letter finds you in good health. I am {name}, studying Year – Department in College Name. I am writing this letter to kindly request your permission to participate in the upcoming Hackathon organized by Organizer Name.

The hackathon is scheduled to be held on {date} at {location}. This event is focused on enhancing practical knowledge, problem-solving skills, and teamwork through real-world technical challenges related to domain like AI / Web / Cyber Security / etc.

Participating in this hackathon will help me improve my technical skills, gain hands-on experience, and represent our institution at a competitive level. I assure you that my participation will not affect my academic responsibilities, and I will complete all assigned work on time.

Therefore, I kindly request you to grant me permission to attend this hackathon. I shall be very grateful to you for your support.

Thanking you.

Yours sincerely,
{name}""",
        'request': """Dear {recipient},

I am writing this letter to formally request {request_details}. My name is {name}, and I am a student at this institution. This request is regarding the matter dated {date}.

I believe this request is reasonable and will greatly benefit my academic progress. I have considered all aspects and am confident that this will not negatively impact my studies or the institution.

I kindly request your favorable consideration of this matter. Your support in this regard would be highly appreciated.

Thanking you.

Sincerely,
{name}""",
        'complaint': """Dear {recipient},

I am writing this letter to bring to your attention a matter of concern. My name is {name}, and I am a student at this institution. The issue occurred on {date}, and it involves {complaint_details}.

This situation has caused significant inconvenience and has affected my academic performance. I believe it is important to address this matter promptly to prevent any further issues.

I kindly request your immediate attention to this complaint and appropriate action to resolve it. Your cooperation in this matter is greatly appreciated.

Thanking you.

Sincerely,
{name}""",
        'recommendation': """Dear {recipient},

I am writing this letter to provide a strong recommendation for {recommendation_details}. My name is {name}, and I have known the individual in question for a considerable period. This recommendation is dated {date}.

Based on my observations and interactions, I can confidently say that the individual possesses excellent qualities and skills that make them highly suitable for the position/opportunity. Their dedication, hard work, and positive attitude are truly commendable.

I wholeheartedly recommend this individual and believe they will be an asset in any endeavor they undertake. Your consideration of this recommendation would be greatly appreciated.

Thanking you.

Sincerely,
{name}"""
    }
    template = templates.get(letter_type, "Template not found.")
    return template.format(**data)

if __name__ == '__main__':
    app.run(debug=True)
