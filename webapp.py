from flask import Flask, render_template, request, jsonify, send_from_directory, abort
import subprocess, os, sys, re

app = Flask(__name__, template_folder='templates', static_folder='static')


def clean_crew_output(text: str) -> str:
    """Remove crew formatting characters and extract only the useful report"""
    
    # Extract only the FINAL REPORT section - everything after "===== FINAL REPORT ====="
    if "===== FINAL REPORT =====" in text:
        text = text.split("===== FINAL REPORT =====")[1]
    
    # Remove all Unicode box drawing and special characters
    text = re.sub(r'[╔╕╖╗╘╙╚╝╠╡╢╣╤╥╦╧╨╩╪╫╬─│├┤┬┴┼═║āœā„ªðŸš€ðŸ"‹ðŸ¤–ðŸ"˜ðŸ"€ðŸ"„ðŸ¤"]', '', text, flags=re.IGNORECASE)
    
    # Remove all remaining weird unicode sequences
    text = re.sub(r'â.*?€', '', text)
    text = re.sub(r'ðŸ.*?', '', text)
    text = re.sub(r'[â"‚â"ˆâ"„â"™]', '', text)
    
    # Remove lines that are mostly pipes, dashes, or special characters
    lines = []
    for line in text.split('\n'):
        # Skip if line is mostly special characters or formatting
        if line.strip():
            # Count special characters
            special_chars = sum(1 for c in line if c in '│├┤┬┴┼═║─āœā„ªðŸ š€ "‹¤–"˜"€"„¤')
            if special_chars < len(line.strip()) * 0.3:  # Skip if >30% special chars
                lines.append(line)
    
    result = '\n'.join(lines).strip()
    
    # Remove multiple blank lines
    result = re.sub(r'\n\s*\n\s*\n+', '\n\n', result)
    
    # Remove any remaining stray "Enter research topic:" lines
    result = re.sub(r'Enter research topic:.*', '', result)
    
    return result.strip()


def run_crew_sync(topic: str, timeout: int = 300) -> str:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    
    # Use venv Python executable
    venv_python = os.path.join(os.getcwd(), 'venv', 'Scripts', 'python.exe')
    if not os.path.exists(venv_python):
        venv_python = sys.executable  # Fallback to current Python
    
    try:
        proc = subprocess.run(
            [venv_python, "main.py"],
            input=topic + "\n",
            text=True,
            capture_output=True,
            cwd=os.getcwd(),
            timeout=timeout,
            env=env,
            errors='replace'
        )
        out = proc.stdout
        if proc.stderr:
            out += "\n\n[stderr]\n" + proc.stderr
        
        # Clean the output
        out = clean_crew_output(out)
        return out
    except subprocess.TimeoutExpired:
        return "Timed out after %ss" % timeout
    except Exception as e:
        return f"Error running crew: {e}"


@app.route('/')
def index():
    kb = os.path.join(os.getcwd(), 'knowledge_base')
    os.makedirs(kb, exist_ok=True)
    reports = sorted([f for f in os.listdir(kb) if f.endswith('.txt')], reverse=True)
    return render_template('index.html', reports=reports)


@app.route('/run', methods=['POST'])
def run():
    topic = request.form.get('topic', 'grid integration')
    out = run_crew_sync(topic)
    return jsonify({'output': out})


@app.route('/knowledge_base/<path:filename>')
def serve_report(filename):
    kb = os.path.join(os.getcwd(), 'knowledge_base')
    file_path = os.path.join(kb, filename)
    if not os.path.exists(file_path):
        abort(404)
    return send_from_directory(kb, filename, as_attachment=True)


if __name__ == '__main__':
    # Use port 8502 to avoid conflicts (8501 was used previously)
    app.run(host='0.0.0.0', port=8502)
