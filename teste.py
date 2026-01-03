from flask import Flask

app = Flask(__name__)

@app.route("/")
def ola():
    return "O Flask está funcionando!"

if __name__ == "__main__":
    app.run(debug=True)