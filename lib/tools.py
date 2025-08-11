import mermaid as md
from agents import FunctionTool, function_tool
import os, shutil, subprocess, tempfile
from pathlib import Path
import asyncio
from playwright.async_api import async_playwright
from uuid import uuid4
from lib.s3 import upload_png_to_s3

from dotenv import load_dotenv
load_dotenv()

MERMAID_HTML = """
<!doctype html>
<html>
  <body><div id="app"></div></body>
  <script type="module">
    import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
    window.mermaidReady = (async () => {
      mermaid.initialize({ startOnLoad: false });
      return mermaid;
    })();
  </script>
</html>
"""

async def mermaid_to_svg(mermaid_code: str) -> str:
  async with async_playwright() as p:
    browser = await p.chromium.launch(args=["--no-sandbox"])
    page = await browser.new_page()
    await page.set_content(MERMAID_HTML, wait_until="networkidle")
    # Validate + render
    await page.wait_for_function("() => window.mermaidReady !== undefined")
    svg = await page.evaluate("""
      async (code) => {
        const mermaid = await window.mermaidReady;
        try {
          // parse to validate first
          await mermaid.parse(code);
          const { svg } = await mermaid.render('g1', code);
          return svg;
        } catch (e) {
          return JSON.stringify({ error: String(e) });
        }
      }
    """, mermaid_code)
    await browser.close()
    return svg

def save_svg(svg_text: str, out_svg: str):
  from pathlib import Path
  Path(out_svg).parent.mkdir(parents=True, exist_ok=True)
  with open(out_svg, "w", encoding="utf-8") as f:
    f.write(svg_text)


@function_tool
async def mermaid_to_png(mermaid_code: str, width: int = 1024):
  """Generate a PNG image from Mermaid code.

    Args:
    - mermaid_code (str): The Mermaid code to convert.
    - out (str): The location in the temp file that you want to store the output.

    Output: The url of the generated file 
  """;

  id = str(uuid4())

  out_png = "tmp/" + id + ".png"

  async with async_playwright() as p:
    browser = await p.chromium.launch(args=["--no-sandbox"])
    page = await browser.new_page(viewport={"width": width, "height": width})
    # render svg first
    svg = await mermaid_to_svg(mermaid_code)
    if svg.startswith("{\"error\""):
        raise RuntimeError(svg)
    # put SVG in page and screenshot its bounding box
    await page.set_content(f"<div id='wrap'>{svg}</div>", wait_until="load")
    el = await page.query_selector("#wrap svg")
    box = await el.bounding_box()
    await page.screenshot(path=out_png, clip=box)
    await browser.close()

    # Upload the file to S3

    url = upload_png_to_s3(out_png, id)

    return url
  
  