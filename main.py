from flask import Flask, render_template, redirect, url_for, request, flash
import sqlite3
from datetime import datetime, timedelta
from contextlib import closing
import csv
import io

app = Flask(__name__)
app.secret_key = 'eda-ops-secret-key-change-in-production'


def get_db():
    conn = sqlite3.connect('eda_ops.db')
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(get_db()) as db:
        db.execute('''
            CREATE TABLE IF NOT EXISTS board_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT,
                last_name TEXT,
                email TEXT,
                position TEXT,
                committee TEXT,
                start_date TEXT,
                expiration_date TEXT,
                la_based TEXT,
                notes TEXT
            )
        ''')
        db.execute('''
            CREATE TABLE IF NOT EXISTS grants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                grant_title TEXT,
                grantor TEXT,
                status TEXT,
                due_date TEXT,
                date_submitted TEXT,
                amount REAL,
                purpose TEXT,
                match TEXT,
                effort TEXT,
                link TEXT,
                notes TEXT,
                reason_for_deny TEXT
            )
        ''')
        db.commit()


init_db()


def calculate_days_left(expiration_date_str):
    if not expiration_date_str:
        return None
    try:
        exp_date = datetime.strptime(expiration_date_str, '%m/%d/%Y')
        today = datetime.now()
        delta = exp_date - today
        return delta.days
    except:
        return None


@app.route('/')
def home():
    return redirect(url_for('dashboard'))


@app.route('/dashboard')
def dashboard():
    with closing(get_db()) as db:
        members = db.execute('SELECT * FROM board_members').fetchall()
        active_board = len(members)

        expiring_6m = 0
        for member in members:
            days_left = calculate_days_left(member['expiration_date'])
            if days_left is not None and 0 <= days_left <= 180:
                expiring_6m += 1

        grant_stats = db.execute('''
            SELECT status, SUM(amount) as total
            FROM grants
            GROUP BY status
        ''').fetchall()

    return render_template('dashboard.html',
                           active_board=active_board,
                           expiring_6m=expiring_6m,
                           grant_stats=grant_stats)


@app.route('/board')
def board_list():
    sort_by = request.args.get('sort', 'last_name')
    
    # Map sort options to database columns
    sort_columns = {
        'name': 'last_name',
        'role': 'position',
        'committee': 'committee',
        'expiration': 'expiration_date'
    }
    
    sort_column = sort_columns.get(sort_by, 'last_name')
    
    with closing(get_db()) as db:
        members = db.execute(
            f'SELECT * FROM board_members ORDER BY {sort_column}').fetchall()
        members_with_days = []
        for m in members:
            member_dict = dict(m)
            member_dict['days_left'] = calculate_days_left(
                m['expiration_date'])
            members_with_days.append(member_dict)

    return render_template('board.html', members=members_with_days, sort_by=sort_by)


@app.route('/board/update/<int:member_id>', methods=['POST'])
def board_update(member_id):
    with closing(get_db()) as db:
        db.execute(
            '''
            UPDATE board_members
            SET expiration_date = ?, position = ?, notes = ?
            WHERE id = ?
        ''',
            (request.form.get('expiration_date'), request.form.get('position'),
             request.form.get('notes'), member_id))
        db.commit()
    return redirect(url_for('board_list'))


@app.route('/board/import', methods=['POST'])
def board_import():
    if 'csv_file' not in request.files:
        flash('No file uploaded')
        return redirect(url_for('board_list'))

    file = request.files['csv_file']
    if file.filename == '':
        flash('No file selected')
        return redirect(url_for('board_list'))

    if file and file.filename.endswith('.csv'):
        stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
        csv_reader = csv.DictReader(stream)

        with closing(get_db()) as db:
            count = 0
            for row in csv_reader:
                db.execute(
                    '''
                    INSERT INTO board_members 
                    (first_name, last_name, email, position, committee, start_date, expiration_date, la_based, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (row.get('first_name', ''), row.get('last_name', ''),
                      row.get('email', ''), row.get('position', ''),
                      row.get('committee', ''), row.get('start_date', ''),
                      row.get('expiration_date', ''), row.get(
                          'la_based', ''), row.get('notes', '')))
                count += 1
            db.commit()

        flash(f'Successfully imported {count} board members')
    else:
        flash('Please upload a CSV file')

    return redirect(url_for('board_list'))


@app.route('/grants')
def grants_list():
    status_filter = request.args.get('status', 'All')
    sort_by = request.args.get('sort', 'due_date')
    
    # Map sort options to database columns
    sort_columns = {
        'due_date': 'due_date',
        'status': 'status',
        'amount': 'amount DESC',
        'grantor': 'grantor',
        'grant_title': 'grant_title'
    }
    
    sort_column = sort_columns.get(sort_by, 'due_date')

    with closing(get_db()) as db:
        if status_filter and status_filter != 'All':
            grants = db.execute(
                f'SELECT * FROM grants WHERE status = ? ORDER BY {sort_column}',
                (status_filter, )).fetchall()
        else:
            grants = db.execute(
                f'SELECT * FROM grants ORDER BY {sort_column}').fetchall()

    return render_template('grants.html',
                           grants=grants,
                           status_filter=status_filter,
                           sort_by=sort_by)


@app.route('/grants/update/<int:grant_id>', methods=['POST'])
def grants_update(grant_id):
    with closing(get_db()) as db:
        db.execute(
            '''
            UPDATE grants
            SET status = ?, amount = ?, notes = ?
            WHERE id = ?
        ''', (request.form.get('status'), request.form.get('amount'),
              request.form.get('notes'), grant_id))
        db.commit()
    return redirect(url_for('grants_list'))


@app.route('/grants/import', methods=['POST'])
def grants_import():
    if 'csv_file' not in request.files:
        flash('No file uploaded')
        return redirect(url_for('grants_list'))

    file = request.files['csv_file']
    if file.filename == '':
        flash('No file selected')
        return redirect(url_for('grants_list'))

    if file and file.filename.endswith('.csv'):
        stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
        csv_reader = csv.DictReader(stream)

        with closing(get_db()) as db:
            count = 0
            for row in csv_reader:
                db.execute(
                    '''
                    INSERT INTO grants 
                    (grant_title, grantor, status, due_date, date_submitted, amount, purpose, match, effort, link, notes, reason_for_deny)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (row.get('grant_title', ''), row.get('grantor', ''),
                      row.get('status', ''), row.get('due_date', ''),
                      row.get('date_submitted', ''), row.get('amount', 0)
                      or 0, row.get('purpose', ''), row.get('match', ''),
                      row.get('effort', ''), row.get('link', ''),
                      row.get('notes', ''), row.get('reason_for_deny', '')))
                count += 1
            db.commit()

        flash(f'Successfully imported {count} grants')
    else:
        flash('Please upload a CSV file')

    return redirect(url_for('grants_list'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
