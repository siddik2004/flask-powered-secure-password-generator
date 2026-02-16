from flask import Flask, render_template, request, jsonify
import string
import secrets

app = Flask(__name__)

MAX_LENGTH = 64

def parse_bool(value):
    return str(value).lower() == "true"

def generate_password(length, use_upper, use_lower, use_digits, use_special):
    pools = []

    if use_upper:
        pools.append(string.ascii_uppercase)
    if use_lower:
        pools.append(string.ascii_lowercase)
    if use_digits:
        pools.append(string.digits)
    if use_special:
        pools.append(string.punctuation)

    if not pools:
        return None

    # Ensure at least one character from each selected pool
    password_chars = [secrets.choice(pool) for pool in pools]

    all_chars = ''.join(pools)
    remaining_length = length - len(password_chars)

    password_chars += [
        secrets.choice(all_chars) for _ in range(remaining_length)
    ]

    secrets.SystemRandom().shuffle(password_chars)
    return ''.join(password_chars)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json() or {}

    try:
        length = int(data.get("length", 12))
    except ValueError:
        length = 12

    length = max(4, min(length, MAX_LENGTH))

    use_upper = parse_bool(data.get("use_upper", True))
    use_lower = parse_bool(data.get("use_lower", True))
    use_digits = parse_bool(data.get("use_digits", True))
    use_special = parse_bool(data.get("use_special", True))

    if password := generate_password(
        length, use_upper, use_lower, use_digits, use_special
    ):
        return jsonify({"password": password})
    else:
        return jsonify({"error": "Select at least one character type"}), 400

if __name__ == "__main__":
    app.run(debug=True)
