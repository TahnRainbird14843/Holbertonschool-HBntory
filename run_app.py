from client_web.client_websocket import end_user_page
from backoffice.web_api import backoffice_page
from flask import Flask

app = Flask('HBntory')
app.register_blueprint(end_user_page)
app.register_blueprint(backoffice_page)

if __name__ == "__main__":
    app.run(debug=True)
