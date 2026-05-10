"""Gemini Model Adapter for OpenAI Agents SDK."""
import json
import uuid
from typing import Any, AsyncIterator, Optional
import requests
from agents.models.interface import Model, ModelTracing
from agents.items import ModelResponse, TResponseInputItem, TResponseStreamEvent
from agents.model_settings import ModelSettings
from agents.tool import Tool
from agents.agent_output import AgentOutputSchemaBase
from agents.handoffs import Handoff
from agents.usage import Usage
from openai.types.responses import ResponseOutputMessage, ResponseFunctionToolCall, ResponseOutputText
from openai.types.responses.response_prompt_param import ResponsePromptParam
import os
from dotenv import load_dotenv

load_dotenv()


class GeminiModelAdapter(Model):
    """Adapter to use Gemini API with OpenAI Agents SDK."""

    def __init__(self, model_name: str = "gemini-2.5-flash"):
        self.model_name = model_name
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"

    def _convert_tools_to_gemini_format(self, tools: list[Tool]) -> list[dict]:
        """Convert OpenAI tools to Gemini function declarations."""
        gemini_functions = []

        for tool in tools:
            if hasattr(tool, 'params_json_schema'):
                # Clean the schema - remove fields Gemini doesn't support
                schema = tool.params_json_schema.copy()

                # Remove additionalProperties (Gemini doesn't support it)
                if 'additionalProperties' in schema:
                    del schema['additionalProperties']

                # Remove title (not needed by Gemini)
                if 'title' in schema:
                    del schema['title']

                # Clean properties recursively
                if 'properties' in schema:
                    for prop_name, prop_value in schema['properties'].items():
                        if isinstance(prop_value, dict):
                            if 'title' in prop_value:
                                del prop_value['title']

                function_declaration = {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": schema
                }
                gemini_functions.append(function_declaration)

        return gemini_functions

    def _convert_messages_to_gemini_format(
        self,
        system_instructions: str | None,
        input: str | list[TResponseInputItem]
    ) -> tuple[str, list[dict]]:
        """Convert OpenAI messages to Gemini format."""
        system_prompt = system_instructions or ""

        # Handle string input
        if isinstance(input, str):
            return system_prompt, [{"role": "user", "parts": [{"text": input}]}]

        # Handle list of messages
        contents = []
        for item in input:
            print(f"[GEMINI ADAPTER] Processing item: type={type(item).__name__}")

            # Handle both dict and object formats
            if isinstance(item, dict):
                # Dict format from SDK
                item_type = item.get('type', 'message')
                role = item.get('role', 'user')
                content = item.get('content', '')

                print(f"[GEMINI ADAPTER] Dict item - type: {item_type}, role: {role}")

                # Handle tool result messages
                if item_type == 'function_result' or role == 'tool':
                    print(f"[GEMINI ADAPTER] Tool result detected: {item}")
                    # Gemini expects function responses in a specific format
                    function_name = item.get('name', 'unknown')
                    function_response = item.get('content', '')

                    # Add function response to contents
                    contents.append({
                        "role": "function",
                        "parts": [{
                            "functionResponse": {
                                "name": function_name,
                                "response": {
                                    "result": function_response
                                }
                            }
                        }]
                    })
                    continue

                # Convert role
                gemini_role = "user" if role == "user" else "model"

                # Extract text content
                if isinstance(content, str):
                    text_content = content
                elif isinstance(content, list):
                    text_content = ""
                    for content_item in content:
                        if isinstance(content_item, dict) and 'text' in content_item:
                            text_content += content_item['text']
                        elif hasattr(content_item, 'text'):
                            text_content += content_item.text
                else:
                    text_content = str(content)

                if text_content:
                    contents.append({
                        "role": gemini_role,
                        "parts": [{"text": text_content}]
                    })

            elif hasattr(item, 'type'):
                # Object format
                item_type = getattr(item, 'type', 'unknown')
                item_class = type(item).__name__
                print(f"[GEMINI ADAPTER] Object item - type: {item_type}, class: {item_class}")

                # Handle ToolCallOutputItem (this is what the SDK sends for tool results)
                if item_class == 'ToolCallOutputItem':
                    print(f"[GEMINI ADAPTER] ToolCallOutputItem detected!")
                    print(f"[GEMINI ADAPTER] Item attributes: {[a for a in dir(item) if not a.startswith('_')]}")

                    # Extract tool call information
                    tool_call = getattr(item, 'tool_call', None)
                    output = getattr(item, 'output', None)

                    if tool_call:
                        function_name = getattr(tool_call, 'name', 'unknown')
                        print(f"[GEMINI ADAPTER] Tool name: {function_name}")
                        print(f"[GEMINI ADAPTER] Tool output: {str(output)[:200]}")

                        # Format for Gemini
                        contents.append({
                            "role": "function",
                            "parts": [{
                                "functionResponse": {
                                    "name": function_name,
                                    "response": {
                                        "result": str(output) if output is not None else ""
                                    }
                                }
                            }]
                        })
                        continue

                # Handle tool result items - check for various possible type names
                if item_type in ('function_result', 'tool_result') or item_class in ('FunctionResultItem', 'ToolResultItem'):
                    print(f"[GEMINI ADAPTER] Function result object detected")
                    print(f"[GEMINI ADAPTER] Item attributes: {[a for a in dir(item) if not a.startswith('_')]}")

                    # Try different attribute names
                    function_name = getattr(item, 'name', None) or getattr(item, 'tool_name', None) or getattr(item, 'function_name', 'unknown')
                    function_response = getattr(item, 'content', None) or getattr(item, 'result', None) or getattr(item, 'output', '')

                    print(f"[GEMINI ADAPTER] Function name: {function_name}")
                    print(f"[GEMINI ADAPTER] Function response: {str(function_response)[:200]}")

                    contents.append({
                        "role": "function",
                        "parts": [{
                            "functionResponse": {
                                "name": function_name,
                                "response": {
                                    "result": str(function_response)
                                }
                            }
                        }]
                    })
                    continue

                if item_type == 'message' or type(item).__name__ == 'MessageOutputItem':
                    role = getattr(item, 'role', 'user')
                    gemini_role = "user" if role == "user" else "model"
                    text_content = ""

                    if hasattr(item, 'content'):
                        content = item.content
                        if isinstance(content, str):
                            text_content = content
                        elif isinstance(content, list):
                            for content_item in content:
                                if hasattr(content_item, 'text'):
                                    text_content += content_item.text
                                elif isinstance(content_item, dict) and 'text' in content_item:
                                    text_content += content_item['text']

                    if text_content:
                        contents.append({
                            "role": gemini_role,
                            "parts": [{"text": text_content}]
                        })

        print(f"[GEMINI ADAPTER] Final contents to send: {len(contents)} messages")
        for i, c in enumerate(contents):
            print(f"[GEMINI ADAPTER] Content {i}: role={c.get('role')}, parts={len(c.get('parts', []))}")

        return system_prompt, contents

    async def get_response(
        self,
        system_instructions: str | None,
        input: str | list[TResponseInputItem],
        model_settings: ModelSettings,
        tools: list[Tool],
        output_schema: AgentOutputSchemaBase | None,
        handoffs: list[Handoff],
        tracing: ModelTracing,
        *,
        previous_response_id: str | None,
        conversation_id: str | None,
        prompt: ResponsePromptParam | None,
    ) -> ModelResponse:
        """Get response from Gemini API."""

        print(f"\n[GEMINI ADAPTER] ========== GET_RESPONSE CALLED ==========")
        print(f"[GEMINI ADAPTER] Model: {self.model_name}")
        print(f"[GEMINI ADAPTER] Input type: {type(input)}")
        print(f"[GEMINI ADAPTER] Input: {input if isinstance(input, str) else f'List with {len(input)} items'}")
        print(f"[GEMINI ADAPTER] System instructions length: {len(system_instructions) if system_instructions else 0}")
        print(f"[GEMINI ADAPTER] Tools count: {len(tools)}")
        if tools:
            print(f"[GEMINI ADAPTER] Tool names: {[t.name for t in tools]}")

        system_prompt, contents = self._convert_messages_to_gemini_format(
            system_instructions, input
        )

        print(f"[GEMINI ADAPTER] Converted contents count: {len(contents)}")
        print(f"[GEMINI ADAPTER] Contents: {contents}")

        # Build request payload
        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": model_settings.temperature or 0.7,
                "maxOutputTokens": 2048,
            }
        }

        # Add system instruction if available
        if system_prompt:
            payload["systemInstruction"] = {
                "parts": [{"text": system_prompt}]
            }

        # Add tools if available
        if tools:
            gemini_functions = self._convert_tools_to_gemini_format(tools)
            if gemini_functions:
                payload["tools"] = [{
                    "functionDeclarations": gemini_functions
                }]

        try:
            print(f"[GEMINI ADAPTER] Sending POST request to: {self.base_url}")
            print(f"[GEMINI ADAPTER] Payload keys: {payload.keys()}")
            print(f"[GEMINI ADAPTER] Payload: {json.dumps(payload, indent=2)[:1000]}")

            response = requests.post(
                f"{self.base_url}?key={self.api_key}",
                json=payload,
                timeout=30
            )

            print(f"[GEMINI ADAPTER] Response status: {response.status_code}")

            # Log the full error response for debugging
            if response.status_code != 200:
                print(f"[ERROR] Gemini API Status: {response.status_code}")
                print(f"[ERROR] Gemini API Response: {response.text}")
                error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
                error_message = error_data.get('error', {}).get('message', 'Unknown error')
                print(f"[ERROR] Error message: {error_message}")

                # Return a helpful error message
                text_content = ResponseOutputText(
                    type="output_text",
                    text=f"I encountered an API error: {error_message}. Please check the model name and API key configuration.",
                    annotations=[]
                )

                output_message = ResponseOutputMessage(
                    id=str(uuid.uuid4()),
                    type="message",
                    role="assistant",
                    status="completed",
                    content=[text_content]
                )

                return ModelResponse(
                    output=[output_message],
                    usage=Usage(input_tokens=0, output_tokens=0),
                    response_id=None
                )

            response.raise_for_status()
            data = response.json()

            print(f"[GEMINI ADAPTER] Response received successfully")
            print(f"[GEMINI ADAPTER] Response data: {json.dumps(data, indent=2)[:2000]}")

            # Parse Gemini response
            if "candidates" in data and len(data["candidates"]) > 0:
                candidate = data["candidates"][0]
                content = candidate.get("content", {})
                parts = content.get("parts", [])

                print(f"[GEMINI ADAPTER] Candidate parts count: {len(parts)}")
                print(f"[GEMINI ADAPTER] Parts: {parts}")

                # Check for function calls
                function_calls = []
                text_response = ""

                for i, part in enumerate(parts):
                    print(f"[GEMINI ADAPTER] Processing part {i}: {part.keys()}")
                    if "functionCall" in part:
                        # Gemini wants to call a function
                        func_call = part["functionCall"]
                        print(f"[GEMINI ADAPTER] Function call detected: {func_call['name']}")
                        print(f"[GEMINI ADAPTER] Function args: {func_call.get('args', {})}")
                        function_calls.append({
                            "id": f"call_{str(uuid.uuid4())[:8]}",
                            "type": "function",
                            "function": {
                                "name": func_call["name"],
                                "arguments": json.dumps(func_call.get("args", {}))
                            }
                        })
                    elif "text" in part:
                        text_response += part["text"]
                        print(f"[GEMINI ADAPTER] Text part: {part['text'][:200]}")

                print(f"[GEMINI ADAPTER] Total function calls: {len(function_calls)}")
                print(f"[GEMINI ADAPTER] Total text response length: {len(text_response)}")

                # Build ModelResponse
                if function_calls:
                    # Return tool calls
                    print(f"[GEMINI ADAPTER] Building response with {len(function_calls)} tool calls")
                    tool_calls = []
                    for fc in function_calls:
                        print(f"[GEMINI ADAPTER] Creating tool call: {fc['function']['name']}")
                        tool_calls.append(ResponseFunctionToolCall(
                            call_id=fc["id"],
                            type="function_call",
                            name=fc["function"]["name"],
                            arguments=fc["function"]["arguments"]
                        ))

                    output_message = ResponseOutputMessage(
                        id=str(uuid.uuid4()),
                        type="message",
                        role="assistant",
                        status="completed",
                        content=[],
                        tool_calls=tool_calls
                    )

                    print(f"[GEMINI ADAPTER] Returning ModelResponse with tool calls")
                    return ModelResponse(
                        output=[output_message],
                        usage=Usage(input_tokens=0, output_tokens=0),
                        response_id=None
                    )
                else:
                    # Return text response
                    print(f"[GEMINI ADAPTER] Building text response")
                    print(f"[GEMINI ADAPTER] Text content: '{text_response[:200]}'")

                    final_text = text_response.strip() if text_response else "I'm here to help! Try asking me about products or your cart."
                    print(f"[GEMINI ADAPTER] Final text: '{final_text[:200]}'")

                    text_content = ResponseOutputText(
                        type="output_text",
                        text=final_text,
                        annotations=[]
                    )

                    output_message = ResponseOutputMessage(
                        id=str(uuid.uuid4()),
                        type="message",
                        role="assistant",
                        status="completed",
                        content=[text_content]
                    )

                    print(f"[GEMINI ADAPTER] Returning ModelResponse with text")
                    return ModelResponse(
                        output=[output_message],
                        usage=Usage(input_tokens=0, output_tokens=0),
                        response_id=None
                    )

            # Fallback
            text_content = ResponseOutputText(
                type="output_text",
                text="I couldn't generate a response. Please try again.",
                annotations=[]
            )

            output_message = ResponseOutputMessage(
                id=str(uuid.uuid4()),
                type="message",
                role="assistant",
                status="completed",
                content=[text_content]
            )

            return ModelResponse(
                output=[output_message],
                usage=Usage(input_tokens=0, output_tokens=0),
                response_id=None
            )

        except Exception as e:
            print(f"[ERROR] Gemini API error: {e}")

            text_content = ResponseOutputText(
                type="output_text",
                text="I'm experiencing technical difficulties. Please try again.",
                annotations=[]
            )

            output_message = ResponseOutputMessage(
                id=str(uuid.uuid4()),
                type="message",
                role="assistant",
                status="completed",
                content=[text_content]
            )

            return ModelResponse(
                output=[output_message],
                usage=Usage(input_tokens=0, output_tokens=0),
                response_id=None
            )

    def stream_response(
        self,
        system_instructions: str | None,
        input: str | list[TResponseInputItem],
        model_settings: ModelSettings,
        tools: list[Tool],
        output_schema: AgentOutputSchemaBase | None,
        handoffs: list[Handoff],
        tracing: ModelTracing,
        *,
        previous_response_id: str | None,
        conversation_id: str | None,
        prompt: ResponsePromptParam | None,
    ) -> AsyncIterator[TResponseStreamEvent]:
        """Streaming not implemented for Gemini."""
        raise NotImplementedError("Streaming not supported for Gemini adapter")
