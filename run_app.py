from client_web.client_websocket import end_user_page
from backoffice.web_api import backoffice_page
from flask import Flask
from database.create_tables import create_tables
from database.initialize_database import initialize_database

app = Flask('HBntory',
            static_url_path='',
            static_folder='Docs',
            template_folder='templates')
app.register_blueprint(end_user_page)
app.register_blueprint(backoffice_page)

if __name__ == "__main__":
    create_tables()
    initialize_database()
    app.run(debug=True)
