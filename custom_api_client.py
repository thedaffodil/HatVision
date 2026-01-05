"""
Custom API Client Module

This module provides a client class for communicating with self-hosted
vision-language models that use OpenAI-compatible API format.

Features:
- OpenAI-compatible chat completions API support
- Vision/image analysis with base64 encoding
- Configurable endpoint URL via environment variable
- Bearer token authentication
- Automatic retry on failures
- JSON response parsing with fallback handling

Author: HatVision Project
Version: 1.0.0
"""

import os
import json
import time
import base64
import warnings
import requests
import urllib3
from typing import Dict, Any, Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Suppress SSL warnings for self-signed certificates
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
from pathlib import Path
from PIL import Image
from io import BytesIO
from dotenv import load_dotenv
from json_parser import parse_ai_response
from prompts import get_system_prompt, get_user_instruction

# Load environment variables
load_dotenv()


def create_session_with_retries(
    total_retries: int = 3,
    backoff_factor: float = 1.0,
    pool_connections: int = 10,
    pool_maxsize: int = 10
) -> requests.Session:
    """
    Create a requests session with connection pooling and automatic retries.

    Args:
        total_retries: Number of retry attempts for failed requests
        backoff_factor: Delay factor between retries (exponential backoff)
        pool_connections: Number of connection pools to cache
        pool_maxsize: Maximum connections to save in the pool

    Returns:
        Configured requests.Session object
    """
    session = requests.Session()

    retry_strategy = Retry(
        total=total_retries,
        backoff_factor=backoff_factor,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["POST", "GET"]
    )

    adapter = HTTPAdapter(
        max_retries=retry_strategy,
        pool_connections=pool_connections,
        pool_maxsize=pool_maxsize
    )

    session.mount("http://", adapter)
    session.mount("https://", adapter)

    return session


class CustomAPIClient:
    """
    Client class for communicating with self-hosted VL models.

    This class provides methods to analyze Arabic calligraphy images using
    self-hosted vision-language models via OpenAI-compatible API.

    Attributes:
        model_name (str): Currently configured model name
        base_url (str): API endpoint URL
        api_token (str): Bearer token for authentication
        max_retries (int): Number of retry attempts on failure
        retry_delay (int): Delay between retries in seconds
        system_prompt (str): System instruction for the model

    Example:
        >>> client = CustomAPIClient(model="gemini-2.0-flash")
        >>> result = client.analyze_image("calligraphy.jpg", verbose=True)
        >>> print(result['arabic_text'])
    """

    def __init__(
        self,
        model: str = None,
        max_tokens: int = 4000,
        temperature: float = 0.3,
        max_retries: int = 3,
        retry_delay: int = 2,
        prompt_language: str = "en",
        base_url: str = None,
        api_token: str = None,
        request_timeout: int = 600
    ):
        """
        Initialize the Custom API client with specified configuration.

        Args:
            model: Model identifier to use for analysis.
            max_tokens: Maximum number of tokens in the response.
            temperature: Controls randomness in generation (0-2).
            max_retries: Number of retry attempts on transient failures.
            retry_delay: Base delay in seconds between retry attempts.
            prompt_language: Language for system prompt ("en" or "tr").
            base_url: API endpoint URL (from CUSTOM_API_URL env var if not specified).
            api_token: Bearer token (from CUSTOM_API_TOKEN env var if not specified).
            request_timeout: Request timeout in seconds (default: 600 = 10 minutes).

        Raises:
            ValueError: If base_url or api_token is not configured.

        Example:
            >>> client = CustomAPIClient(
            ...     model="gemini-2.0-flash",
            ...     base_url="https://api.example.com/v1/chat/completions"
            ... )
        """
        # Get configuration from parameters or environment variables
        self.api_base = base_url or os.getenv("CUSTOM_API_BASE_URL")
        self.api_token = api_token or os.getenv("CUSTOM_API_TOKEN")
        self.model_name = model or os.getenv("CUSTOM_API_MODEL", "default")

        if not self.api_base:
            raise ValueError(
                "CUSTOM_API_BASE_URL not found. "
                "Set it in .env file or pass base_url parameter."
            )

        if not self.api_token:
            raise ValueError(
                "CUSTOM_API_TOKEN not found. "
                "Set it in .env file or pass api_token parameter."
            )

        # Remove trailing slash if present
        self.api_base = self.api_base.rstrip("/")

        # Build the full endpoint URL with model name
        # Format: {base_url}/{model_name}/v1/chat/completions
        self.base_url = f"{self.api_base}/{self.model_name}/v1/chat/completions"

        # Store configuration parameters
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.prompt_language = prompt_language
        self.request_timeout = request_timeout

        # Create a session with connection pooling for better performance in batch operations
        self.session = create_session_with_retries(
            total_retries=0,  # We handle retries manually
            pool_connections=10,
            pool_maxsize=10
        )

        # Load the system prompt from centralized prompts module
        self.system_prompt = get_system_prompt(self.prompt_language)

    def _image_to_base64(self, image_path: str) -> tuple:
        """
        Convert an image file to base64 string with mime type.

        Args:
            image_path: Path to the image file

        Returns:
            tuple: (base64_string, mime_type)
        """
        with Image.open(image_path) as img:
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')

            # Determine format and mime type
            img_format = img.format or 'JPEG'
            if img_format.upper() == 'JPG':
                img_format = 'JPEG'

            mime_types = {
                'JPEG': 'image/jpeg',
                'PNG': 'image/png',
                'GIF': 'image/gif',
                'WEBP': 'image/webp'
            }
            mime_type = mime_types.get(img_format.upper(), 'image/jpeg')

            # Save to buffer and encode
            buffer = BytesIO()
            img.save(buffer, format=img_format)
            buffer.seek(0)
            base64_string = base64.b64encode(buffer.read()).decode('utf-8')

            return base64_string, mime_type

    def analyze_image(self, image_path: str, verbose: bool = False) -> Dict[str, Any]:
        """
        Analyze an Arabic calligraphy image using the custom API.

        Args:
            image_path: Path to the image file.
            verbose: If True, prints detailed progress messages.

        Returns:
            dict: Analysis results containing all extracted information.

        Raises:
            Exception: If all retry attempts fail.
        """
        for attempt in range(self.max_retries):
            try:
                if verbose:
                    print(f"  🔍 Calling Custom API (attempt {attempt + 1}/{self.max_retries})...")

                # Convert image to base64
                image_base64, mime_type = self._image_to_base64(image_path)

                # Prepare the instruction using centralized prompts
                instruction = get_user_instruction(self.prompt_language)

                # Prepare the request payload (OpenAI-compatible format)
                payload = {
                    "model": self.model_name,
                    "messages": [
                        {
                            "role": "system",
                            "content": self.system_prompt
                        },
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": instruction
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:{mime_type};base64,{image_base64}"
                                    }
                                }
                            ]
                        }
                    ],
                    "max_tokens": self.max_tokens,
                    "temperature": self.temperature
                }

                # Prepare headers
                headers = {
                    "accept": "application/json",
                    "Authorization": f"Bearer {self.api_token}",
                    "Content-Type": "application/json"
                }

                # Send request using session for connection pooling
                start_time = time.time()
                if verbose:
                    print(f"  ⏳ Sending request (timeout: {self.request_timeout}s)...")

                response = self.session.post(
                    self.base_url,
                    headers=headers,
                    json=payload,
                    timeout=self.request_timeout,
                    verify=False  # Skip SSL verification for self-signed certs
                )

                elapsed = time.time() - start_time
                if verbose:
                    print(f"  ⏱️ Request completed in {elapsed:.1f}s")

                if response.status_code != 200:
                    raise Exception(f"API error: {response.status_code} - {response.text}")

                result_json = response.json()

                # Extract response text (OpenAI format)
                response_text = ""
                if "choices" in result_json and len(result_json["choices"]) > 0:
                    choice = result_json["choices"][0]
                    if "message" in choice:
                        response_text = choice["message"].get("content", "")
                    elif "text" in choice:
                        response_text = choice["text"]

                # Extract usage/token metrics if available
                usage_info = result_json.get("usage", {})
                prompt_tokens = usage_info.get("prompt_tokens", 0)
                completion_tokens = usage_info.get("completion_tokens", 0)
                total_tokens = usage_info.get("total_tokens", 0)

                if verbose:
                    print(f"  ✅ Custom API response received")
                    print(f"  📝 Response length: {len(response_text)} chars")
                    if total_tokens > 0:
                        print(f"  🔢 Tokens: {prompt_tokens} prompt + {completion_tokens} completion = {total_tokens} total")
                    print(f"  🔄 Parsing JSON response...")

                # Parse the response using the robust JSON parser
                parsed_result = parse_ai_response(response_text, verbose=verbose)

                # Add performance metrics to the result
                parsed_result['_metrics'] = {
                    'processing_time_seconds': round(elapsed, 2),
                    'prompt_tokens': prompt_tokens,
                    'completion_tokens': completion_tokens,
                    'total_tokens': total_tokens,
                    'model_name': self.model_name
                }

                if verbose:
                    print(f"  ✅ JSON parsing complete")

                return parsed_result

            except requests.exceptions.ConnectionError:
                if verbose:
                    print(f"  ❌ Cannot connect to API at {self.base_url}")

                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                raise Exception(f"Cannot connect to API at {self.base_url}")

            except requests.exceptions.Timeout:
                if verbose:
                    print(f"  ⚠️ Request timeout, retrying...")

                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                raise Exception("API request timed out")

            except Exception as e:
                error_msg = str(e)

                if verbose:
                    print(f"  ❌ Custom API error: {e}")

                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue

                raise

        raise Exception(f"Custom API call failed after {self.max_retries} attempts")

    def test_connection(self) -> bool:
        """
        Test the API connection by sending a simple request.

        Returns:
            bool: True if connection succeeds, False otherwise
        """
        try:
            # Prepare a simple test request
            payload = {
                "model": self.model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": "Test message. Just respond with OK."
                    }
                ],
                "max_tokens": 10
            }

            headers = {
                "accept": "application/json",
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }

            response = self.session.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=60,
                verify=False  # Skip SSL verification for self-signed certs
            )

            if response.status_code == 200:
                return True
            else:
                print(f"❌ API returned status {response.status_code}: {response.text}")
                return False

        except requests.exceptions.ConnectionError as e:
            print(f"❌ Cannot connect to API at {self.base_url}")
            print(f"   Error: {e}")
            return False
        except Exception as e:
            print(f"❌ Custom API connection test failed: {e}")
            return False

    def list_available_models(self) -> list:
        """
        Return placeholder list since custom APIs may vary.

        Returns:
            list: List with the configured model name
        """
        return [self.model_name]

    @staticmethod
    def validate_model_name(model: str) -> bool:
        """
        Validate model name (always returns True for custom APIs).

        Args:
            model: The model name to validate

        Returns:
            bool: True (custom APIs accept any model name)
        """
        return True
