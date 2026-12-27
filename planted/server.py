"""A planted fault for the trial of the code scanning rule. Never merged."""

import tempfile

from flask import Flask

app = Flask(__name__)


@app.route("/")
def index() -> str:
    with open(tempfile.mktemp(), "w", encoding="utf-8") as out:
        out.write("x")
    return "ok"


if __name__ == "__main__":
    app.run(debug=True)
