from app import init_db, get_db

if __name__ == '__main__':
    print('Creating database and seeding sample todos...')
    init_db()
    db = get_db()
    db.execute('INSERT INTO todos (title, description) VALUES (?, ?)', ('Buy groceries', 'Milk, eggs, bread'))
    db.execute('INSERT INTO todos (title, description, done) VALUES (?, ?, ?)', ('Call Alice', 'Discuss project updates', 1))
    db.commit()
    print('Done. Database at instance/todos.db')
