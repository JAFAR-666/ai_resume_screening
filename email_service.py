from flask_mail import Message

def send_email(mail, to, subject, body):
    msg = Message(subject, recipients=[to])
    msg.body = body
    mail.send(msg)
