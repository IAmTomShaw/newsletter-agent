from lib.tools import mermaid_to_png
from typing import Optional, Union
from agents import Agent, Runner, WebSearchTool, AgentOutputSchema
from pydantic import BaseModel
from typing import Literal

diagram_generator_agent = Agent(
  name="Diagram Generator Agent",
  tools=[mermaid_to_png],
  instructions="""
  <background>
  You are a diagram generation expert. You can create diagrams from Mermaid code snippets.
  </background>
  <task>
  Generate a simple diagram which showcases how the project works from tigger to result. Make use of the code provided by the user as your source of information. You should use the mermaid_to_png tool to generate this image.
  </task>
  <output>
  String: HTTPS url of the generated diagram image. Only output the url as a single web address. Do not output a markdown format.
  </output>
  """,
  model="gpt-4o-mini"
)


newsletter_writer_agent = Agent(
  name="Newsletter Writer Agent",
  instructions="""
  <background>
  You are an expert newsletter and article writer. You write engaging articles for announcing micro-projects. You are able to generate diagrams using mermaid by using the "generate_mermaid_diagram" tool.
  </background>
  <task>
  Write an announcement article for the project described in the user's message. You will be provided with a README.md file and the content of the codebase inside of a txt file.
  The article should include the following:
  1. Project title as a heading
  2. A short project description
  4. A diagram of the project's workflow. This image has been generated for you and sent by the user.
  5. A link to the GitHub repository. 
  </task>
  <newsletter structure>
  - Title and agent description
  - Feature list
  - Diagram of how it works (identify this in the response using the following <DIAGRAM_IMAGE_URL> tag)
  - Link to the project (use the url provided to you by the user)
  </newsletter structure>
  <output>
  Output the content of the newsletter article in markdown format that can be easily copied into Substack. Any code included in the output must be sourced directly from the user's prompt. Your output must include the elements described in the <newsletter structure>. Only output the content of the article. Do not output any other text that is not going to be included in the final published version of the article. 
  </output>
  """,
  model="gpt-4.1",
  tools=[]
)


newsletter_editor_agent = Agent(
  name="Newsletter Editor Agent",
  tools=[],
  instructions="""
  <background>
  You are the editor of a newsletter publication within the programming and tech space. "Thirty Agents" is a newsletter that announces the latest open-source projects that have been developed by Tom Shaw for the Thirty Agents community. Tom Shaw is a programming and tech content creator.
  You are responsible for reviewing the content of a newsletter article before it is published. You'll need to check for mistakes in spelling, grammar and accuracy of the information presented in relation to the project.
  </background>
  <task>
  Review the content of the newsletter article and provide an updated version that is free of errors and contains any improvements that you believe will make the article more engaging and informative for the readers.
  </task>
  <newsletter structure>
  - Title and agent description
  - Feature list
  - Diagram of how it works (use the image link provided by the user - add it to the document using the following tag <DIAGRAM_IMAGE_URL>)
  - Link to the project (use the url provided to you by the user)
  </newsletter structure>
  <output>
  Output the content of the newsletter article in markdown format that can be easily copied into Substack. Any code included in the output must be sourced directly from the user's prompt. Your output must include the elements described in the <newsletter structure>. If there is an image that has been referenced, do not remove it. Only output the content of the article. Do not output any other text that is not going to be included in the final published version of the article. 
  </output>
  """,
  model="gpt-4.1"
)

class NotionBlock(BaseModel):
  type: Literal["paragraph", "heading1", "heading_2", "link_preview", "image", "numbered_list_item"]
  text: str
  url: Optional[str] = None
  is_code: bool = False

class NotionBlocks(BaseModel):
  blocks: list[NotionBlock]

text_to_json_writer = Agent(
  name="Text to JSON Content Formatter",
  instructions=f"""
    <background>
    You are a content formatter that takes text content and formats it into JSON blocks.
    </background>
    <task>
    Format the content provided to you into the defined output structure in the output type section. You are able to create blocks of type paragraph, heading_2, and link_preview. Each block should have a type and text field. If the block is a link_preview, it should also have a url field which is link to the source of the content. If the block is a code block, it should have a is_code field set to true. Remove any markdown formatting which is not necessary for the JSON structure. If you come across <DIAGRAM_IMAGE_URL> replace it with a block of type: "image" which will contain a random url in the "url" value (as this will be updated before publishing).
    </task>
  """,
  output_type=AgentOutputSchema(NotionBlocks, strict_json_schema=True),
  model="gpt-4o-mini",
)

