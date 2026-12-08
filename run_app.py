from client_web.client_websocket import end_user_page
from backoffice.web_api import backoffice_page
from flask import Flask
from backoffice.admin_routes import admin_bp

app = Flask('HBntory',
            static_url_path='',
            static_folder='Docs',
            template_folder='templates')
app.register_blueprint(end_user_page)
app.register_blueprint(backoffice_page)
app.register_blueprint(admin_bp)

if __name__ == "__main__":
    app.run(debug=True)
