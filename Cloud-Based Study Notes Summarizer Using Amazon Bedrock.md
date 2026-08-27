# Cloud-Based Study Notes Summarizer Using Amazon Bedrock

## Recommended project title

**Cloud-Based Study Notes Summarizer Using Amazon Bedrock** is the recommended title. It is simple enough for a beginner project, but it still demonstrates the important cloud-computing ideas of a managed AI service, API-based inference, IAM authorization, regional cloud resources, and a web application client.

Other possible titles are **AI Text Summarizer with Amazon Bedrock**, **Serverless AI Learning Assistant**, and **Cloud AI Question Generator**. The first title is the strongest choice for a classroom demonstration because the input, processing, and output are easy to understand.

## Project idea

The application provides a small web page where a user pastes lecture notes, textbook material, or technical content. The Flask application sends the text to the Amazon Bedrock Runtime Converse API. A foundation model creates a structured response containing a key idea, important points, a simple explanation, and review questions. The generated response is then displayed in the browser.

This project intentionally uses a small architecture. The web interface and application logic run in Flask, while the generative-AI inference runs in Amazon Bedrock. The application does not store submitted text in a database, which keeps the project easy to understand and reduces the number of AWS services that must be configured.

> **Important:** Use sample or non-confidential notes during demonstrations. This project is an educational prototype and is not a substitute for a production security, privacy, or cost review.

## Learning objectives

After completing the project, a student should be able to explain how a client application sends a request to a managed cloud AI service, how an AWS IAM identity authorizes the request, how a model is selected by `modelId`, and how the application extracts the generated text from the response. The student should also be able to describe the difference between the application region and the Bedrock model availability in that region.

Amazon Bedrock's Converse operation provides a consistent message-based interface for models that support it, so the application can keep the same request structure while changing the model configuration. The AWS Python documentation recommends Converse over model-specific `InvokeModel` requests when supported because it simplifies multi-turn and cross-model application code [1] [2]. The Converse call requires the `bedrock:InvokeModel` permission [1] [3].

## Architecture

The system has four logical components:

| Component | Responsibility | Technology |
|---|---|---|
| User browser | Accepts study notes and displays the result | HTML and CSS |
| Web application | Validates input, builds the prompt, and handles errors | Python Flask |
| AWS SDK client | Sends the request to the managed AI endpoint | Boto3 `bedrock-runtime` |
| Foundation model | Generates the study summary | Amazon Bedrock model, default `amazon.nova-micro-v1:0` |

The request flow is:

1. The user opens the Flask page and enters study notes.
2. Flask validates that the input is not empty and is below the configured demonstration limit.
3. Boto3 calls `bedrock-runtime.converse` with a system instruction, a user message, and inference settings.
4. Amazon Bedrock invokes the selected foundation model in the configured AWS Region.
5. Flask extracts the text from the response and renders it in the result panel.

The AWS documentation states that the Converse API is available through the Bedrock Runtime endpoint and supports message roles, content blocks, system instructions, and common inference configuration fields [2].

## Folder structure

```text
bedrock-study-summarizer/
├── app.py
├── test_bedrock.py
├── test_app_local.py
├── requirements.txt
├── .env.example
├── README.md
├── templates/
│   └── index.html
├── static/
│   └── style.css
└── docs/
    ├── architecture.mmd
    ├── architecture.png
    ├── iam-policy.json
    └── presentation-notes.md
```

| File | Purpose |
|---|---|
| `app.py` | Flask routes, input validation, Bedrock request, response extraction, and user-friendly errors |
| `test_bedrock.py` | Small smoke test for credentials, permissions, model access, and the Converse call |
| `test_app_local.py` | Offline Flask route checks that do not call Bedrock |
| `.env.example` | Example runtime configuration values |
| `templates/index.html` | Browser form and result page |
| `static/style.css` | Responsive visual design |
| `requirements.txt` | Python dependencies |
| `docs/iam-policy.json` | Example policy for the demonstration |
| `docs/architecture.mmd` | Editable Mermaid architecture diagram |
| `docs/presentation-notes.md` | Suggested presentation and viva explanation |

## Prerequisites

You need an AWS account, Python 3.10 or later, the AWS CLI, and an IAM identity that is allowed to invoke the selected Bedrock model. AWS's Python getting-started guide also requires Boto3 authentication to be configured before running API examples [3].

You should choose an AWS Region where the selected model is available. The sample defaults to `us-east-1`, but this is a configuration default rather than a requirement. Check the Amazon Bedrock model catalog in your AWS account and set `AWS_REGION` and `BEDROCK_MODEL_ID` to values supported by your account and Region. The Bedrock model-access documentation explains that access can depend on provider-specific prerequisites and permissions [4].

## Step 1: Install the project

Open a terminal in the project directory and create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## Step 2: Configure AWS authentication

The recommended local-development approach is to configure the AWS CLI rather than putting access keys in the Python source code:

```bash
aws configure
```

Provide an access key, secret key, default Region, and output format only when you have been instructed to use those credentials by the AWS account owner. Never commit credentials to Git, paste them into `app.py`, or put them in the HTML files. Boto3 automatically searches the standard AWS credential and role locations.

For an EC2 deployment, prefer an IAM instance profile instead of long-lived access keys. For a local classroom demonstration, an AWS CLI profile is sufficient:

```bash
export AWS_PROFILE=default
export AWS_REGION=us-east-1
```

## Step 3: Give the application permission

For a beginner demonstration, attach the example policy in `docs/iam-policy.json` to the IAM user, role, or instance profile used by the application. The policy allows only the Bedrock inference action used by this project. In a production system, replace the wildcard resource with a model-specific resource or a carefully designed inference-profile policy after verifying the exact resource format for the chosen model.

The key permission is:

```text
bedrock:InvokeModel
```

This permission is required for the Converse operation according to the Boto3 reference and Bedrock user guide [1] [2]. If the selected model is a third-party model, the account may also need provider- or Marketplace-specific setup. Verify model access in the Bedrock console before testing.

## Step 4: Select the model

The code reads the model ID from the `BEDROCK_MODEL_ID` environment variable. If it is not set, it uses:

```text
amazon.nova-micro-v1:0
```

You can change it without editing the source code:

```bash
export BEDROCK_MODEL_ID=amazon.nova-micro-v1:0
```

Use the exact model ID shown in the Bedrock console or the current AWS model documentation for your Region. Model IDs and availability can change, so configuration through an environment variable is safer than scattering the ID throughout the code.

## Step 5: Test Bedrock before starting Flask

Run the smoke test:

```bash
python test_bedrock.py
```

A successful response prints the Region, model ID, and a short generated reply. If this test fails, fix AWS credentials, IAM permissions, model access, Region, or model ID before testing the web page.

## Step 6: Run the offline application checks

The repository includes a local check for the Flask health endpoint and form validation. It does not call Amazon Bedrock and therefore does not incur inference usage:

```bash
AWS_EC2_METADATA_DISABLED=true python test_app_local.py
```

The expected result is `Local Flask route checks passed.`

## Step 7: Run the web application

Start Flask with:

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser. Paste a short paragraph such as the following:

```text
Amazon S3 is an object storage service. It stores data as objects inside buckets. Objects can be accessed through APIs, and S3 provides high durability. Common uses include backup, static website assets, data lakes, and application files.
```

Click **Generate summary**. The request can take several seconds because the application is making a network call to the managed Bedrock service.

The `/health` route is also available for a simple local check:

```bash
curl http://127.0.0.1:5000/health
```

## How the source code works

The `app.py` file creates a Bedrock Runtime client with `boto3.client("bedrock-runtime", region_name=AWS_REGION)`. The `summarize_text` function creates a Converse-compatible message. It sends a system instruction that defines the assistant's behavior and a user message containing the notes. The request also sets `maxTokens`, `temperature`, and `topP` to control the size and variability of the response.

The response is read from the output message. The implementation joins every returned text block instead of assuming that there will always be exactly one block. This makes the extraction function more tolerant of response variations. The application catches common Boto3 and AWS client errors and converts them into messages that a student can understand without exposing a Python traceback in the browser.

The HTML template uses a standard POST form. Flask fills the template variables with the current model, Region, input limit, generated summary, or error message. The CSS file provides the two-panel layout, responsive mobile behavior, color system, and accessible focus styles.

## Cloud-computing concepts demonstrated

| Concept | Where it appears in the project |
|---|---|
| Managed service | Amazon Bedrock hosts and exposes foundation models through an API |
| API consumption | Boto3 sends a `Converse` request over the Bedrock Runtime endpoint |
| IAM authorization | The application identity needs `bedrock:InvokeModel` |
| Region selection | `AWS_REGION` determines the regional Bedrock Runtime client |
| Configuration management | Model ID, Region, port, and input limit use environment variables |
| Client-server model | Browser sends form data to Flask; Flask calls Bedrock and returns HTML |
| Fault handling | AWS exceptions are converted into actionable application messages |
| Horizontal deployment path | The same Flask application can later run on EC2, ECS, or another Python host |

## Optional EC2 deployment discussion

For a stronger cloud-computing demonstration, deploy the Flask application to a small EC2 instance. Install Python and the project dependencies on the instance, attach an IAM instance profile containing the Bedrock permission, set the environment variables, and run the application behind a production WSGI server such as Gunicorn. Open only the required inbound port in the security group, or place the application behind a load balancer and HTTPS reverse proxy.

The first version should be demonstrated locally because it reduces deployment risk. You can then explain that the web server is portable: the only cloud-specific operation is the Bedrock Runtime call, and the AWS SDK obtains credentials from the local profile or the EC2 role without changing the application logic.

## Troubleshooting

| Error or symptom | Likely reason | Resolution |
|---|---|---|
| `Unable to locate credentials` | Boto3 cannot find an AWS profile, role, or environment credentials | Run `aws configure`, select the correct profile, or attach an EC2 instance role |
| `AccessDeniedException` | The identity lacks `bedrock:InvokeModel`, or model access is not ready | Check the IAM policy, model access, account restrictions, and Region |
| `ResourceNotFoundException` | The model ID is not available in the selected Region | Check the model catalog and update `BEDROCK_MODEL_ID` or `AWS_REGION` |
| `ValidationException` | The request shape or model configuration is not accepted | Verify the model ID and use a supported Converse request configuration |
| The page loads but summary fails | Flask is running, but the Bedrock request failed | Run `python test_bedrock.py` and read the terminal error |
| Slow response | Model inference and network latency | Use shorter notes and a smaller `maxTokens` value for the demonstration |

## Limitations and improvements

This version does not authenticate application users, persist summaries, upload documents, stream tokens, or enforce production-grade rate limits. These limitations are deliberate because the project is intended to be easy to make and easy to explain.

A second version could add Amazon S3 for note storage, Amazon Cognito for user sign-in, DynamoDB for summary history, Bedrock Guardrails for content controls, and `ConverseStream` for streaming output. It could also accept a PDF after adding safe file validation and a document-processing path. Each addition should be introduced only after the basic Converse call works.

## Suggested project conclusion

The project shows how cloud computing allows an application developer to consume a powerful AI capability without training or hosting a foundation model. The Flask application remains small because Amazon Bedrock provides the managed model endpoint, while IAM controls access and Boto3 provides the SDK integration. Therefore, the project is a practical beginner example of using a cloud-managed generative-AI service through a secure API.

## References

[1]: https://docs.aws.amazon.com/boto3/latest/reference/services/bedrock-runtime/client/converse.html "Boto3 Bedrock Runtime Converse reference"

[2]: https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html "Amazon Bedrock inference using the Converse API"

[3]: https://docs.aws.amazon.com/bedrock/latest/userguide/getting-started-api-ex-python.html "Run Amazon Bedrock API requests through Boto3"

[4]: https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html "Amazon Bedrock model access"
