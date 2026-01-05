"""
Ollama Client Module

This module provides a client class for communicating with Ollama's local API
to analyze Arabic calligraphy images using vision-language models.

Ollama allows running LLMs locally without API costs, supporting various
vision-capable models like LLaVA, Llama 3.2 Vision, and others.

Features:
- Local inference with no API costs
- Privacy-preserving (data stays on your machine)
- Support for multiple vision-language models
- Automatic retry on failures
- JSON response parsing with fallback handling

Author: HatVision Project
Version: 1.0.0
"""

import os
import json
import time
import re
import base64
import requests
from typing import Dict, Any, Optional
from pathlib import Path
from PIL import Image
from io import BytesIO
from dotenv import load_dotenv
from json_parser import parse_ai_response

# Load environment variables
load_dotenv()


class OllamaClient:
    """
    Client class for communicating with Ollama's local API.

    This class provides methods to analyze Arabic calligraphy images using
    locally-running vision-language models via Ollama.

    Attributes:
        SUPPORTED_MODELS (list): List of supported vision-capable models
        model_name (str): Currently configured model name
        base_url (str): Ollama API base URL
        max_retries (int): Number of retry attempts on failure
        retry_delay (int): Delay between retries in seconds
        system_prompt (str): System instruction for the model

    Example:
        >>> client = OllamaClient(model="llava:13b")
        >>> result = client.analyze_image("calligraphy.jpg", verbose=True)
        >>> print(result['arabic_text'])
    """

    # List of supported vision-capable Ollama models
    SUPPORTED_MODELS = [
        # LLaVA models (recommended for vision tasks)
        "llava:7b",
        "llava:13b",
        "llava:34b",
        "llava-llama3:8b",
        "llava-phi3:3.8b",

        # Llama 3.2 Vision models
        "llama3.2-vision:11b",
        "llama3.2-vision:90b",

        # BakLLaVA
        "bakllava:7b",

        # MiniCPM-V (efficient vision model)
        "minicpm-v:8b",

        # Moondream (lightweight)
        "moondream:1.8b",

        # Generic/custom models
        "custom-vision",
    ]

    def __init__(
        self,
        model: str = "llava:13b",
        max_tokens: int = 4000,
        temperature: float = 0.3,
        max_retries: int = 3,
        retry_delay: int = 2,
        prompt_language: str = "en",
        base_url: str = None
    ):
        """
        Initialize the Ollama client with specified configuration.

        Args:
            model: Ollama model identifier to use for analysis.
            max_tokens: Maximum number of tokens in the response.
            temperature: Controls randomness in generation (0-2).
            max_retries: Number of retry attempts on transient failures.
            retry_delay: Base delay in seconds between retry attempts.
            prompt_language: Language for system prompt ("en" or "tr").
            base_url: Ollama API base URL (default: http://localhost:11434).

        Example:
            >>> client = OllamaClient(
            ...     model="llava:13b",
            ...     base_url="http://localhost:11434"
            ... )
        """
        # Get base URL from parameter or environment variable
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

        # Remove trailing slash if present
        self.base_url = self.base_url.rstrip("/")

        # Store configuration parameters
        self.model_name = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.prompt_language = prompt_language

        # Load the system prompt
        self.system_prompt = self._get_system_prompt(self.prompt_language)

    def _get_system_prompt(self, language: str = "en") -> str:
        """Returns the system prompt for Arabic calligraphy analysis."""
        if language == "tr":
            return self._get_turkish_system_prompt()
        else:
            return self._get_english_system_prompt()

    def _get_english_system_prompt(self) -> str:
        """Returns the English system prompt."""
        return """You are an EXPERT analyst in Arabic calligraphy art and Islamic calligraphy. You have deep knowledge of Quranic verses and Islamic texts.

Your tasks:
1. Extract the Arabic text from the image COMPLETELY and ACCURATELY (including all letters and diacritical marks)
2. Provide the Latin transliteration of the Arabic text
3. Translate the text to Turkish AND English
4. Determine if the text is a Quran verse
5. If it is a verse, provide the surah name in both Turkish and English
6. Provide the verse number
7. Explain your reasoning in both Turkish and English
8. Evaluate the calligraphy complexity level
9. Provide detailed technical notes

IMPORTANT: Respond ONLY in the following JSON format, no other text:

{
    "arabic_text": "Extracted Arabic text (empty string if none)",
    "latinized_transcription": "Latin transliteration of Arabic text",
    "turkish_translation": "Turkish translation (MUST be in Turkish language)",
    "english_translation": "English translation",
    "is_quran_verse": true or false,
    "surah_name_turkish": "Surah name in Turkish (null if not a verse)",
    "surah_name_english": "Surah name in English (null if not a verse)",
    "verse_number": "Verse number or range (null if not a verse)",
    "reasoning_turkish": "Detailed reasoning in Turkish",
    "reasoning_english": "Detailed reasoning in English",
    "confidence": 0.85,
    "calligraphy_complexity": 3,
    "complexity_reasoning": "Explanation about calligraphy complexity",
    "technical_notes_turkish": "Technical notes in Turkish",
    "technical_notes_english": "Technical notes in English"
}

CONFIDENCE SCORE: A value between 0.00 and 1.00 based on text readability, verse matching, and image quality.

CALLIGRAPHY COMPLEXITY: An integer between 1 and 5.
1 = Very Low (clear, standard calligraphy)
2 = Low (largely legible, light stylization)
3 = Medium (noticeably stylized, moderate ornamentation)
4 = High (heavy ornamentation, geometric composition)
5 = Very High (extremely ornate, abstract layout)

Output ONLY valid JSON, no markdown code blocks, no explanations."""

    def _get_turkish_system_prompt(self) -> str:
        """Returns the Turkish system prompt."""
        return """Sen Arapça hat sanatı ve İslami kaligrafi konusunda UZMAN bir analistin. Kuran ayetleri ve İslami metinler konusunda derin bilgiye sahipsin.

Görevlerin:
1. Görseldeki Arapça metni TAM ve DOĞRU şekilde çıkarmak
2. Arapça metnin Latin harfleriyle okunuşunu vermek
3. Metni Türkçe'ye ve İngilizce'ye çevirmek
4. Metnin Kuran'dan bir ayet olup olmadığını tespit etmek
5. Eğer ayetse, sure adını Türkçe ve İngilizce olarak vermek
6. Ayet numarasını vermek
7. Tespit gerekçelerini açıklamak
8. Hat sanatının karmaşıklık seviyesini değerlendirmek
9. Detaylı teknik notlar sunmak

ÖNEMLI: SADECE aşağıdaki JSON formatında yanıt ver, başka metin ekleme:

{
    "arabic_text": "Çıkarılan Arapça metin",
    "latinized_transcription": "Arapça metnin Latin harfleriyle okunuşu",
    "turkish_translation": "Türkçe çeviri",
    "english_translation": "İngilizce çeviri",
    "is_quran_verse": true veya false,
    "surah_name_turkish": "Sure adı Türkçe (değilse null)",
    "surah_name_english": "Sure adı İngilizce (değilse null)",
    "verse_number": "Ayet numarası (değilse null)",
    "reasoning_turkish": "Türkçe gerekçe",
    "reasoning_english": "İngilizce gerekçe",
    "confidence": 0.85,
    "calligraphy_complexity": 3,
    "complexity_reasoning": "Karmaşıklık açıklaması",
    "technical_notes_turkish": "Türkçe teknik notlar",
    "technical_notes_english": "İngilizce teknik notlar"
}

SADECE geçerli JSON çıktısı ver, markdown kod bloğu veya açıklama ekleme."""

    def _image_to_base64(self, image_path: str) -> str:
        """
        Convert an image file to base64 string.

        Args:
            image_path: Path to the image file

        Returns:
            str: Base64 encoded image string
        """
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def analyze_image(self, image_path: str, verbose: bool = False) -> Dict[str, Any]:
        """
        Analyze an Arabic calligraphy image using Ollama.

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
                    print(f"  🔍 Calling Ollama API (attempt {attempt + 1}/{self.max_retries})...")

                # Convert image to base64
                image_base64 = self._image_to_base64(image_path)

                # Prepare the prompt
                if self.prompt_language == "tr":
                    instruction = "Bu Arapça hat sanatı görselini analiz et ve belirtilen JSON formatında sonuçları ver."
                else:
                    instruction = "Analyze this Arabic calligraphy image and provide results in the specified JSON format."

                full_prompt = f"{self.system_prompt}\n\n{instruction}"

                # Prepare the request payload
                payload = {
                    "model": self.model_name,
                    "prompt": full_prompt,
                    "images": [image_base64],
                    "stream": False,
                    "options": {
                        "temperature": self.temperature,
                        "num_predict": self.max_tokens,
                    }
                }

                # Send request to Ollama
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=300  # 5 minute timeout for local models
                )

                if response.status_code != 200:
                    raise Exception(f"Ollama API error: {response.status_code} - {response.text}")

                result_json = response.json()
                response_text = result_json.get("response", "")

                if verbose:
                    print(f"  ✅ Ollama response received")

                # Parse the response using the robust JSON parser
                return parse_ai_response(response_text, verbose=verbose)

            except requests.exceptions.ConnectionError:
                if verbose:
                    print(f"  ❌ Cannot connect to Ollama at {self.base_url}")
                    print(f"     Make sure Ollama is running: ollama serve")

                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                raise Exception(f"Cannot connect to Ollama at {self.base_url}. Is Ollama running?")

            except Exception as e:
                error_msg = str(e)

                if verbose:
                    print(f"  ❌ Ollama error: {e}")

                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue

                raise

        raise Exception(f"Ollama API call failed after {self.max_retries} attempts")

    def test_connection(self) -> bool:
        """
        Test the connection to Ollama.

        Returns:
            bool: True if connection succeeds, False otherwise
        """
        try:
            # Check if Ollama is running
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code != 200:
                print(f"❌ Ollama API returned status {response.status_code}")
                return False

            # Check if the model is available
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]

            # Check for exact match or prefix match (e.g., "llava:13b" matches "llava:13b-v1.6")
            model_found = any(
                self.model_name == name or name.startswith(self.model_name.split(":")[0])
                for name in model_names
            )

            if not model_found:
                print(f"⚠️ Model '{self.model_name}' not found. Available models: {model_names}")
                print(f"   Pull it with: ollama pull {self.model_name}")
                return False

            return True

        except requests.exceptions.ConnectionError:
            print(f"❌ Cannot connect to Ollama at {self.base_url}")
            print(f"   Start Ollama with: ollama serve")
            return False
        except Exception as e:
            print(f"❌ Ollama connection test failed: {e}")
            return False

    def list_available_models(self) -> list:
        """
        Get list of locally available Ollama models.

        Returns:
            list: List of available model names
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [m.get("name", "") for m in models]
        except Exception as e:
            print(f"⚠️ Could not retrieve model list: {e}")

        return self.SUPPORTED_MODELS

    @staticmethod
    def validate_model_name(model: str) -> bool:
        """
        Check if a model name is in the supported models list.

        For Ollama, we're more flexible since users can have custom models.

        Args:
            model: The model name to validate

        Returns:
            bool: True (Ollama accepts any model name)
        """
        # Ollama is flexible with model names, so we accept anything
        return True
