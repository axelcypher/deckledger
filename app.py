"""Entry point: `gunicorn app:app` in the container, `python app.py` for a local debug server.

The application itself is the `ophir_cards` package next to this file.
"""
from ophir_cards import app
from ophir_cards.web import require_secret_key
from secret_files import check_secret_files

# gunicorn and docker-entrypoint.sh import this module; without a SECRET_KEY of their own they get
# no further. Only the local debug server may sign sessions with the public development key.
require_secret_key(debug=__name__ == "__main__")
# SECRET_KEY_FILE was read on import; unreadable files of the other secrets stop the start here too.
check_secret_files(["OAUTH_CLIENT_SECRET", "EBAY_CLIENT_SECRET", "EBAY_VERIFICATION_TOKEN"])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
