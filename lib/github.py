import os
import tempfile
import aiohttp
import asyncio
from urllib.parse import urlparse
import zipfile

async def download_github_repo(repo_url, dest_folder='temp'):
	"""
	Asynchronously downloads the contents of a public GitHub repository as a zip file and extracts it to dest_folder.
	Args:
		repo_url (str): The URL of the GitHub repository.
		dest_folder (str): The folder to extract the repo into (default: 'temp').
	Returns:
		str: Path to the extracted repository folder.
	"""
	parsed = urlparse(repo_url)
	path_parts = parsed.path.strip('/').split('/')
	if len(path_parts) < 2:
		raise ValueError('Invalid GitHub repository URL')
	owner, repo = path_parts[0], path_parts[1].replace('.git', '')
	zip_urls = [
		f'https://github.com/{owner}/{repo}/archive/refs/heads/main.zip',
		f'https://github.com/{owner}/{repo}/archive/refs/heads/master.zip',
	]
	os.makedirs(dest_folder, exist_ok=True)
	for zip_url in zip_urls:
		try:
			async with aiohttp.ClientSession() as session:
				async with session.get(zip_url, timeout=30) as response:
					if response.status == 200:
						with tempfile.NamedTemporaryFile(delete=False, suffix='.zip') as tmp_zip:
							while True:
								chunk = await response.content.read(8192)
								if not chunk:
									break
								tmp_zip.write(chunk)
							tmp_zip_path = tmp_zip.name
						with zipfile.ZipFile(tmp_zip_path, 'r') as zip_ref:
							zip_ref.extractall(dest_folder)
						os.remove(tmp_zip_path)
						extracted_folder = os.path.join(dest_folder, os.listdir(dest_folder)[0])
						return extracted_folder
		except Exception:
			continue
	raise Exception(f'Failed to download repo from {repo_url}')
