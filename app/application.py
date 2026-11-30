import os
import traceback
from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, session, url_for
from markupsafe import Markup
from app.components.retriever import create_qa_chain

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(24)


def nl2br(value):
    if value is None:
        return ""
    return Markup(str(value).replace("\n", "<br>\n"))


app.jinja_env.filters["nl2br"] = nl2br


def extract_answer(response)  -> str:
    if response is None:
        return ""
    if isinstance(response, dict):
        for key in ("result", "answer", "output_text", "text"):
            val = response.get(key)
            if val:
                return str(val).strip()
        return str(response).strip()
    return str(response).strip()


@app.route("/", methods=["GET", "POST"])
def index():
    if "messages" not in session:
        session["messages"] = []
    error_msg = None

    if request.method == "POST":
        user_input = (request.form.get("prompt") or "").strip()
        if user_input:
            messages = list(session["messages"])            
            messages.append({"role": "user", "content": user_input})
            session["messages"] = messages

            try:
                qa_chain = create_qa_chain()
                if qa_chain is None:
                    raise RuntimeError("create_qa_chain() returned None.")
                
                response = qa_chain.invoke({"query": user_input})
                answer = extract_answer(response)
                if not answer:
                    answer = "No response recieved from the model."
                messages = list(session["messages"])
                messages.append({"role": "assistant", "content": answer})
                session["messages"] = messages
                session.modified = True

            except Exception as e:
                traceback.print_exc()
                error_msg = f"Error : {repr(e)}"
    

    return render_template(
        "index.html", 
        messages=session.get("messages", []),
        error=error_msg,
    )


@app.route("/clear" , methods=["GET", "POST"])
def clear():
    session.pop("messages", None)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)

