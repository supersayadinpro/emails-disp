from flask import Flask, request, render_template, redirect, url_for
import smtplib
import time
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

progresso = {
    "total": 0,
    "enviados": 0,
    "status": "parado"
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/enviar', methods=['POST'])
def enviar():
    global progresso

    email_remetente = request.form['email']
    senha = request.form['senha']
    assunto = request.form['assunto']
    mensagem = request.form['mensagem']
    emails = [e.strip() for e in request.form['emails'].split(',') if e.strip()]

    progresso["total"] = len(emails)
    progresso["enviados"] = 0
    progresso["status"] = "enviando"

    def enviar_emails():
        global progresso

        try:
            servidor = smtplib.SMTP('smtp.gmail.com', 587)
            servidor.starttls()
            servidor.login(email_remetente, senha)

            for email in emails:
                msg = MIMEMultipart()
                msg['From'] = email_remetente
                msg['To'] = email
                msg['Subject'] = assunto
                msg.attach(MIMEText(mensagem, 'plain'))

                try:
                    servidor.sendmail(email_remetente, email, msg.as_string())
                    progresso["enviados"] += 1
                    time.sleep(2)
                except:
                    pass

            servidor.quit()
            progresso["status"] = "finalizado"

        except:
            progresso["status"] = "erro"

    threading.Thread(target=enviar_emails).start()

    return redirect(url_for('status'))

@app.route('/status')
def status():
    return render_template('status.html')

@app.route('/progresso')
def progresso_api():
    return progresso


# IMPORTANTE PARA DEPLOY
import os
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))