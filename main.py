from flask import Flask
from routes import bp
app = Flask(__name__)
app.secret_key = "1234abcd"
app.register_blueprint(bp)
app.run(debug=True)








