# Newsletter Agent

An AI-powered newsletter generator that analyzes GitHub repositories and automatically creates technical newsletters, complete with diagrams and structured Notion pages. Triggered via API or Notion webhook, this agent streamlines the process of summarizing codebases and sharing updates with your audience.

---

## ⚡️ What It Does

- **Downloads** a GitHub repository and reads code/docs
- **Generates** a technical newsletter draft using AI agents
- **Creates** diagrams to visualize code structure
- **Edits** and formats the newsletter for clarity
- **Converts** the newsletter to Notion blocks and publishes to your Notion workspace
- **Runs** as a FastAPI service with secure API key authentication

---

## 🎯 Use Cases

- Engineering teams sharing weekly project updates
- Open source maintainers summarizing repo changes
- Technical writers automating newsletter creation
- Anyone wanting to turn code into readable, visual content

---

## 🚀 Features

- **Multi-agent workflow**: Writer, Editor, Diagram Generator, and JSON Converter
- **Notion Integration**: Publishes newsletters directly to Notion for review
- **Background Processing**: Fast API responses, no webhook timeouts
- **GitHub Integration**: Works with any public repo
- **Docker Ready**: Easy deployment
- **Pluggable Storage**: Supports AWS S3 or local storage for files/diagrams

---

## 📋 Prerequisites

- Python 3.11+
- Notion API integration
- OpenAI API key (or compatible LLM)
- GitHub access (public repos by default)
- AWS S3 bucket (or alternative file storage, see below)
- Playwright (for diagram/image generation via Mermaid)

---

## ⚙️ Environment Setup

Create a [`.env`](.env ) file in the project root:

```env
# API Security
API_KEY=your-secure-api-key

# Notion Integration
NOTION_API_KEY=secret_notion_token

# OpenAI (or compatible) API Key
OPENAI_API_KEY=your-openai-api-key

# AWS S3 (for file/diagram storage)
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_S3_BUCKET=newsletter-agent-bucket
AWS_S3_REGION=us-east-1

# (Optional) Playwright browser path or config
```

### Getting API Keys

- **Notion**: [Create an integration](https://www.notion.so/my-integrations), copy the token, and share your database with the integration.
- **OpenAI**: [Get your API key](https://platform.openai.com/api-keys).
- **AWS S3**: [Create an IAM user](https://console.aws.amazon.com/iam/), assign S3 permissions, and create a bucket.

---

## 🔧 Installation

### Local Development

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd newsletter-agent
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and config
   ```

4. Install and set up Playwright (for diagram/image generation):
   ```bash
   pip install playwright
   playwright install
   ```

5. Run the application:
   ```bash
   uvicorn main:app --reload
   ```

### Docker Deployment

1. Build the Docker image:
   ```bash
   docker build -t newsletter-agent .
   ```

2. Run with Docker:
   ```bash
   docker run -p 8000:8000 --env-file .env newsletter-agent
   ```

3. Or use Docker Compose:
   ```bash
   docker-compose up --build
   ```

---

## ☁️ File Storage Setup (AWS S3 or Custom)

By default, the agent is set up to use AWS S3 for storing generated diagrams and files.  
**To use S3:**
- Set the AWS credentials and bucket in your [`.env`](.env ) file as shown above.
- Ensure your IAM user has `s3:PutObject` and `s3:GetObject` permissions for the bucket.
- Ensure that the objects can be read by the public (if you want the images to be visible in your newsletter).

**To use another storage provider:**
- Implement a compatible storage backend in [`lib/storage.py`](main.py )
- Update the agent configuration to use your custom storage class

---

## 🖼️ Playwright Setup

Playwright is used for rendering diagrams or screenshots of code.  
**Install and set up:**
```bash
pip install playwright
playwright install
```
If running in Docker, ensure your Dockerfile includes Playwright and browser dependencies.

---

## 📡 API Usage

### Endpoint: `POST /newsletter`

Triggers newsletter generation for a GitHub repo and Notion page.

#### Headers
```
Content-Type: application/json
x-api-key: your-api-key
```

#### Request Body (Notion Webhook Format)
```json
  "data": {
    "id": "notion-page-id",
    "properties": {
      "GitHub": {
        "url": "https://github.com/your/repo"
      }
    }
  }
}
```

#### Response
```json
{
  "status": "processing",
  "message": "Generating Newsletter for GitHub repo: https://github.com/your/repo"
}
```

### Example cURL Request
```bash
curl -X POST "http://localhost:8000/newsletter" \
  -H "Content-Type: application/json" \
  -H "x-api-key: your-api-key" \
  -d '{
    "data": {
      "id": "notion-page-id",
      "properties": {
        "GitHub": {
          "url": "https://github.com/your/repo"
        }
      }
    }
  }'
```

### Health Check
```bash
curl -H "x-api-key: your-api-key" http://localhost:8000/
```

---

## 📝 Notion Webhook Setup

You can trigger the agent from Notion using a button or automation:

1. Add a button in your Notion database using `/button`
2. Configure the button to send a POST request to your `/newsletter` endpoint
3. Set the request body to include the "GitHub" property and page ID as shown above
4. Add your API key in the headers

---

## 🛠️ Project Structure

```
newsletter-agent/
├── main.py                # FastAPI app and agent orchestration
├── agents/                # Agent runner and logic
├── lib/                   # Integrations (GitHub, Notion, storage, etc.)
├── requirements.txt       # Python dependencies
├── Dockerfile             # Container config
├── docker-compose.yml     # Compose file
├── .env                   # Environment variables
└── README.md              # This file
```

---

## 🔒 Security

- All endpoints require an API key (`x-api-key` header)
- Sensitive credentials are loaded from environment variables
- No sensitive data is logged

---

## 📝 Logging

The app logs:
- Incoming requests
- Processing steps and errors
- Notion and GitHub integration events

Monitor logs with:
```bash
docker logs newsletter-agent -f
```

---

## 🐛 Troubleshooting

- **403 Forbidden**: Check your API key and headers
- **400 Bad Request**: Ensure the request body includes the correct properties
- **Notion errors**: Make sure your integration has access to the database/page
- **S3 errors**: Verify AWS credentials and bucket permissions
- **Playwright errors**: Ensure browsers are installed (`playwright install`)

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch
3. Make your changes
4. Add tests if needed
5. Submit a pull request

---

## 📞 Support

- Open an issue in the repository
- Check logs for error details
- Review this README for setup steps

---

Built with ❤️ by [Tom Shaw](https://tomshaw.dev)
