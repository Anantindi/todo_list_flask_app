from flask import Flask, render_template, request, redirect, url_for, flash, g
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / 'instance' / 'todos.db'

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-change-me'
app.config['DATABASE'] = str(DB_PATH)

(DB_PATH.parent).mkdir(parents=True, exist_ok=True)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                done INTEGER NOT NULL DEFAULT 0,
                created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.commit()

init_db()

@app.route('/')
def index():
    db = get_db()
    todos = db.execute(
        'SELECT * FROM todos ORDER BY done ASC, created DESC'
    ).fetchall()
    return render_template('index.html', todos=todos)

@app.route('/add', methods=['GET','POST'])
def add():
    if request.method == 'POST':
        title = request.form.get('title','').strip()
        description = request.form.get('description','').strip()
        if not title:
            flash('Title is required.', 'error')
            return redirect(url_for('add'))
        db = get_db()
        db.execute('INSERT INTO todos (title, description) VALUES (?, ?)', (title, description))
        db.commit()
        flash('Todo added.', 'success')
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/edit/<int:todo_id>', methods=['GET','POST'])
def edit(todo_id):
    db = get_db()
    todo = db.execute('SELECT * FROM todos WHERE id = ?', (todo_id,)).fetchone()
    if not todo:
        flash('Todo not found.', 'error')
        return redirect(url_for('index'))
    if request.method == 'POST':
        title = request.form.get('title','').strip()
        description = request.form.get('description','').strip()
        if not title:
            flash('Title is required.', 'error')
            return redirect(url_for('edit', todo_id=todo_id))
        db.execute('UPDATE todos SET title = ?, description = ? WHERE id = ?', (title, description, todo_id))
        db.commit()
        flash('Todo updated.', 'success')
        return redirect(url_for('index'))
    return render_template('edit.html', todo=todo)

@app.route('/delete/<int:todo_id>', methods=['POST'])
def delete(todo_id):
    db = get_db()
    db.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
    db.commit()
    flash('Todo deleted.', 'success')
    return redirect(url_for('index'))

@app.route('/toggle/<int:todo_id>', methods=['POST'])
def toggle(todo_id):
    db = get_db()
    done = db.execute('SELECT done FROM todos WHERE id = ?', (todo_id,)).fetchone()
    if not done:
        flash('Todo not found.', 'error')
        return redirect(url_for('index'))
    new_state = 0 if done['done'] else 1
    db.execute('UPDATE todos SET done = ? WHERE id = ?', (new_state, todo_id))
    db.commit()
    flash('Todo updated.', 'success')
    return redirect(url_for('index'))

@app.route('/clear_completed', methods=['POST'])
def clear_completed():
    db = get_db()
    db.execute('DELETE FROM todos WHERE done = 1')
    db.commit()
    flash('Completed todos cleared.', 'success')
    return redirect(url_for('index'))

@app.route('/about')
def about():
    return render_template('about.html')

if __name__ == '__main__':
    app.run(debug=True)
