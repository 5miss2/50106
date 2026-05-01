from app import create_app, db

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db}

@app.cli.command()
def init_db():
    db.create_all()
    print('Database initialized!')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
