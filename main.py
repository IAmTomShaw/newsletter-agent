from lib.github import download_github_repo
from lib.agent_templates import newsletter_writer_agent, newsletter_editor_agent, text_to_json_writer, diagram_generator_agent  
import asyncio
from agents import Runner
from lib.file_reader import read_files_in_directory
from lib.notion import convert_json_to_notion_blocks, add_newsletter_to_notion
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.security import APIKeyHeader
from starlette.status import HTTP_403_FORBIDDEN

from dotenv import load_dotenv
import json
import os

load_dotenv()

API_KEY = os.getenv("API_KEY")
API_KEY_NAME = "x-api-key"

async def run_generate_newsletter(notion_id: str, repo_link: str):
    try:
        print("Downloading repository from:", repo_link, flush=True)

        directory = await download_github_repo(repo_link)

        files_string = read_files_in_directory(directory, ['md', 'py'])

        user_prompt = f"""
        <files>
        {files_string}
        </files>
        <github link>
        {repo_link}
        </github link>
        """

        diagram_agent_output = await Runner.run(diagram_generator_agent, user_prompt)

        print("diagram:", diagram_agent_output.final_output, flush=True)

        newsletter_draft = await Runner.run(newsletter_writer_agent, user_prompt)

        edited_newsletter = await Runner.run(newsletter_editor_agent, newsletter_draft.final_output)

        # # Convert to JSON Blocks

        json_blocks = await Runner.run(text_to_json_writer, edited_newsletter.final_output)

        # Print each block from the NotionBlocks Pydantic model
        if hasattr(json_blocks.final_output, 'blocks'):
            notion_blocks = convert_json_to_notion_blocks(json_blocks.final_output, diagram_agent_output.final_output)
            add_newsletter_to_notion(notion_id, notion_blocks)
        else:
            print("final_output is not a NotionBlocks instance. Type:", type(json_blocks.final_output), flush=True)
    except Exception as e:
        print(f"Background task error: {e}", flush=True)

# FastAPI Setup

api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

app = FastAPI()

def verify_api_key(api_key: str = Depends(api_key_header)):
  if api_key != API_KEY:
    raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail="Invalid API Key")
  return api_key

@app.get("/")
def read_root(api_key: str = Depends(verify_api_key)):
  return {"message": "API is working"}


@app.post("/newsletter")
async def run_process(request: dict, background_tasks: BackgroundTasks, api_key: str = Depends(verify_api_key)):
    print(f"Received request: {request}", flush=True)

    properties = request.get("data", {}).get("properties", {})

    print(f"Properties: {properties}", flush=True)

    if not properties or "GitHub" not in properties:
        raise HTTPException(status_code=400, detail="Invalid request: 'GitHub' property is required")

    repo_link = request["data"]["properties"]["GitHub"]["url"]
    page_id = request.get("data", {}).get("id", "")

    print (f"Processing Repo: {repo_link} for page ID: {page_id}")

    if not page_id:
        raise HTTPException(status_code=400, detail="Invalid request: 'Page ID' is required")

    if not repo_link:
        raise HTTPException(status_code=400, detail="Invalid request: 'GitHub' property is required")

    # Add the task to background processing
    background_tasks.add_task(run_generate_newsletter, page_id, repo_link)
    
    # Return immediately
    return {"status": "processing", "message": f"Generating Newsletter for GitHub repo: {repo_link}"}