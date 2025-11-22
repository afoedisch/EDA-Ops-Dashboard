from flask import Flask, render_template, redirect, url_for

app = Flask(__name__)

@app.route('/')
def home():
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/board')
def board_list():
    return render_template('board.html')

@app.route('/grants')
def grants_list():
    return render_template('grants.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
