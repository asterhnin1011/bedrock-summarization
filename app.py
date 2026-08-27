"""Cloud-Based Study Notes Summarizer using Amazon Bedrock.

This beginner project demonstrates how a web application can call a managed
foundation model through the Amazon Bedrock Runtime Converse API.
"""

import os
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from flask import Flask, render_template, request


app = Flask(__name__)

# Configuration is read from environment variables so that credentials and
# deployment settings are not hard-coded in the source code.
AWS_REGION = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-east-1"))
MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "amazon.nova-micro-v1:0")
MAX_INPUT_CHARACTERS = int(os.getenv("MAX_INPUT_CHARACTERS", "12000"))

bedrock_runtime = boto3.client("bedrock-runtime", region_name=AWS_REGION)

SYSTEM_PROMPT = (
    "You are a precise and friendly study assistant. "
    "Summarize only the information provided by the user. "
    "Do not invent facts. Return the answer with these headings: "
    "Key idea, Important points, Simple explanation, and Review questions."
)


def summarize_text(study_text: str) -> str:
    """Send the study text to Amazon Bedrock and return generated text."""
    conversation = [
        {
            "role": "user",
            "content": [
                {
                    "text": (
                        "Create a clear study summary for the following notes. "
                        "Use short paragraphs and a numbered list for the review questions.\n\n"
                        f"STUDY NOTES:\n{study_text}"
                    )
                }
            ],
        }
    ]

    response = bedrock_runtime.converse(
        modelId=MODEL_ID,
        system=[{"text": SYSTEM_PROMPT}],
        messages=conversation,
        inferenceConfig={
            "maxTokens": 600,
            "temperature": 0.2,
            "topP": 0.9,
        },
    )

    # Models can return more than one text content block. Joining all text
    # blocks makes the extraction more robust than reading only index zero.
    output_message = response.get("output", {}).get("message", {})
    content_blocks = output_message.get("content", [])
    text_blocks = [block["text"] for block in content_blocks if "text" in block]
    if not text_blocks:
        raise RuntimeError("Amazon Bedrock returned no text content.")

    return "\n".join(text_blocks).strip()


def friendly_error(error: Exception) -> str:
    """Convert common AWS errors into a useful message for a learner."""
    if isinstance(error, ClientError):
        error_info: dict[str, Any] = error.response.get("Error", {})
        code = error_info.get("Code", "AWS error")
        message = error_info.get("Message", "The AWS request failed.")
        if code == "AccessDeniedException":
            return (
                "Access denied. Check that the IAM identity has "
                "bedrock:InvokeModel permission and that the selected model is available."
            )
        if code in {"ResourceNotFoundException", "ValidationException"}:
            return (
                f"The model or request was not accepted ({code}). "
                "Check BEDROCK_MODEL_ID and AWS_REGION."
            )
        return f"{code}: {message}"

    if isinstance(error, (BotoCoreError, RuntimeError)):
        return str(error)

    return "An unexpected error occurred while creating the summary."


@app.route("/", methods=["GET", "POST"])
def index():
    """Render the form and process submitted study notes."""
    summary = None
    error = None
    submitted_text = ""

    if request.method == "POST":
        submitted_text = request.form.get("study_text", "").strip()

        if not submitted_text:
            error = "Please enter some study notes before clicking Summarize."
        elif len(submitted_text) > MAX_INPUT_CHARACTERS:
            error = (
                f"Please keep the notes below {MAX_INPUT_CHARACTERS:,} characters "
                "for this demonstration."
            )
        else:
            try:
                summary = summarize_text(submitted_text)
            except Exception as exc:  # Keep AWS details out of the browser traceback.
                app.logger.exception("Bedrock request failed")
                error = friendly_error(exc)

    return render_template(
        "index.html",
        summary=summary,
        error=error,
        submitted_text=submitted_text,
        model_id=MODEL_ID,
        aws_region=AWS_REGION,
        max_input_characters=MAX_INPUT_CHARACTERS,
    )


@app.get("/health")
def health():
    """Simple endpoint useful for local checks and cloud deployment probes."""
    return {"status": "ok", "service": "bedrock-study-summarizer"}


if __name__ == "__main__":
    # Debug is disabled by default. Set FLASK_DEBUG=1 only for local development.
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )
