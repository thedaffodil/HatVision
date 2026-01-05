"""
Vertex AI Client Module

This module provides a client class for communicating with Google's Vertex AI
to analyze Arabic calligraphy images. It uses the Vertex AI SDK instead of
the standard Google Generative AI SDK, providing access to enterprise-grade
quotas and features.

The client supports multiple Gemini models and includes features like:
- Automatic retry on rate limit errors
- Safety settings configuration for religious content
- JSON response parsing with fallback handling
- Configurable generation parameters
- GCP project and location configuration

Author: HatVision Project
Version: 1.0.0
"""

import os
import json
import time
import re
from typing import Dict, Any, Optional
from pathlib import Path
import base64
from PIL import Image
from io import BytesIO
from dotenv import load_dotenv
from json_parser import parse_ai_response

# Vertex AI imports
import vertexai
from vertexai.generative_models import (
    GenerativeModel,
    Part,
    SafetySetting,
    HarmCategory,
    HarmBlockThreshold,
    GenerationConfig
)

# Load environment variables from .env file
load_dotenv()


class VertexAIClient:
    """
    Client class for communicating with Google Vertex AI.

    This class provides methods to analyze Arabic calligraphy images using
    Google's Gemini models via Vertex AI. It offers higher quotas and
    enterprise features compared to the standard Google AI Studio API.

    Attributes:
        SUPPORTED_MODELS (list): List of supported Gemini model identifiers
        model_name (str): Currently configured model name
        max_tokens (int): Maximum tokens for API response
        temperature (float): Creativity level for generation (0-2)
        max_retries (int): Number of retry attempts on failure
        retry_delay (int): Delay between retries in seconds
        project_id (str): GCP project ID
        location (str): GCP region for Vertex AI
        model: Initialized GenerativeModel instance
        system_prompt (str): System instruction for the model

    Example:
        >>> client = VertexAIClient(
        ...     model="gemini-2.5-pro",
        ...     project_id="my-project",
        ...     location="us-central1"
        ... )
        >>> result = client.analyze_image("calligraphy.jpg", verbose=True)
        >>> print(result['arabic_text'])
    """

    # List of supported Gemini models on Vertex AI
    SUPPORTED_MODELS = [
        "gemini-2.5-pro-preview-06-05",  # Latest preview
        "gemini-2.5-pro",                 # Stable 2.5
        "gemini-2.0-flash-exp",           # Fast experimental
        "gemini-1.5-pro-002",             # Production stable
        "gemini-1.5-pro",                 # Balanced performance
        "gemini-1.5-flash-002",           # Fast option
        "gemini-1.5-flash",               # Fast and economical
    ]

    def __init__(
        self,
        model: str = "gemini-2.5-pro",
        max_tokens: int = 4000,
        temperature: float = 0.3,
        max_retries: int = 3,
        retry_delay: int = 2,
        prompt_language: str = "en",
        project_id: Optional[str] = None,
        location: str = "us-central1"
    ):
        """
        Initialize the Vertex AI client with specified configuration.

        Sets up the Vertex AI connection, configures generation parameters,
        and initializes safety settings appropriate for analyzing
        religious calligraphy content.

        Args:
            model: Gemini model identifier to use for analysis.
            max_tokens: Maximum number of tokens in the API response.
            temperature: Controls randomness in generation (0-2).
            max_retries: Number of retry attempts on transient failures.
            retry_delay: Base delay in seconds between retry attempts.
            prompt_language: Language for system prompt ("en" or "tr").
            project_id: GCP project ID. If None, uses VERTEX_PROJECT_ID env var.
            location: GCP region for Vertex AI (default: us-central1).

        Raises:
            ValueError: If project_id is not set.

        Example:
            >>> client = VertexAIClient(
            ...     model="gemini-2.5-pro",
            ...     project_id="my-gcp-project",
            ...     location="us-central1"
            ... )
        """
        # Get project ID from parameter or environment variable
        self.project_id = project_id or os.getenv("VERTEX_PROJECT_ID")
        if not self.project_id:
            raise ValueError(
                "VERTEX_PROJECT_ID not found. "
                "Set it in .env file or pass project_id parameter."
            )

        # Get location from parameter or environment variable
        self.location = location or os.getenv("VERTEX_LOCATION", "us-central1")

        # Initialize Vertex AI with project and location
        vertexai.init(project=self.project_id, location=self.location)

        # Store configuration parameters
        self.model_name = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.prompt_language = prompt_language

        # Configure generation parameters
        self.generation_config = GenerationConfig(
            temperature=self.temperature,
            top_p=0.95,
            top_k=40,
            max_output_tokens=self.max_tokens,
        )

        # Configure safety settings to allow religious content analysis
        # Using BLOCK_NONE for maximum permissiveness with religious/artistic content
        self.safety_settings = [
            SafetySetting(
                category=HarmCategory.HARM_CATEGORY_HARASSMENT,
                threshold=HarmBlockThreshold.BLOCK_NONE
            ),
            SafetySetting(
                category=HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                threshold=HarmBlockThreshold.BLOCK_NONE
            ),
            SafetySetting(
                category=HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                threshold=HarmBlockThreshold.BLOCK_NONE
            ),
            SafetySetting(
                category=HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                threshold=HarmBlockThreshold.BLOCK_NONE
            ),
        ]

        # Create the GenerativeModel instance
        self.model = GenerativeModel(
            model_name=self.model_name,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )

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

IMPORTANT: Respond in the following JSON format:

{
    "arabic_text": "Extracted Arabic text (empty string if none)",
    "latinized_transcription": "Latin transliteration of Arabic text (e.g., Bismillahirrahmanirrahim)",
    "turkish_translation": "Turkish translation (MUST be in Turkish language)",
    "english_translation": "English translation",
    "is_quran_verse": true/false,
    "surah_name_turkish": "Surah name in Turkish (null if not a verse, e.g., Fatiha)",
    "surah_name_english": "Surah name in English (null if not a verse, e.g., Al-Fatiha)",
    "verse_number": "Verse number or range (null if not a verse)",
    "reasoning_turkish": "Detailed reasoning in Turkish (MUST be in Turkish language)",
    "reasoning_english": "Detailed reasoning in English",
    "confidence": 0.85,
    "calligraphy_complexity": 3,
    "complexity_reasoning": "Detailed explanation about calligraphy complexity",
    "technical_notes_turkish": "Detailed notes about calligraphy style, quality, features in Turkish (MUST be in Turkish)",
    "technical_notes_english": "Detailed notes about calligraphy style, quality, features in English"
}

CONFIDENCE SCORE CALCULATION - VERY IMPORTANT:
The confidence value must be a NUMERICAL value between 0.00 and 1.00.
When calculating the score, you MUST evaluate these criteria:

1. TEXT READABILITY (0-0.25 points):
   - Text is completely clear and readable: +0.25
   - Text is mostly readable: +0.15-0.20
   - Text is partially readable: +0.05-0.10
   - Text is difficult to read: +0.00-0.05

2. QURAN VERSE MATCHING (0-0.35 points):
   - Text EXACTLY matches a known verse: +0.35
   - Text MOSTLY matches a verse (minor differences): +0.20-0.30
   - Text PARTIALLY matches a verse: +0.10-0.15
   - No match found or uncertain: +0.00

3. SURAH/VERSE IDENTIFICATION (0-0.25 points):
   - Surah and verse number DEFINITELY identified: +0.25
   - Surah identified but verse number uncertain: +0.15
   - Possible surah/verse but not certain: +0.05-0.10
   - Could not identify: +0.00

4. IMAGE QUALITY (0-0.15 points):
   - High resolution, clear image: +0.15
   - Medium quality: +0.08-0.12
   - Low quality, blurry: +0.00-0.05

CALLIGRAPHY COMPLEXITY (calligraphy_complexity) EVALUATION:
The calligraphy_complexity value must be an INTEGER between 1 and 5.

1 - VERY LOW: Clear, legible standard calligraphy
2 - LOW: Largely legible with light stylization
3 - MEDIUM: Noticeably stylized, moderate ornamentation
4 - HIGH: Heavy ornamentation, geometric composition
5 - VERY HIGH: Extremely heavy ornamentation, abstract layout

Only provide JSON response, do not add any other explanation."""

    def _get_turkish_system_prompt(self) -> str:
        """Returns the Turkish system prompt."""
        return """Sen Arapça hat sanatı ve İslami kaligrafi konusunda UZMAN bir analistin. Kuran ayetleri ve İslami metinler konusunda derin bilgiye sahipsin.

Görevlerin:
1. Görseldeki Arapça metni TAM ve DOĞRU şekilde çıkarmak (tüm harfleri, harekatleri dahil)
2. Arapça metnin Latin harfleriyle okunuşunu (transliterasyon) vermek
3. Metni Türkçe'ye ve İngilizce'ye çevirmek
4. Metnin Kuran'dan bir ayet olup olmadığını tespit etmek
5. Eğer ayetse, sure adını Türkçe ve İngilizce olarak vermek
6. Ayet numarasını vermek
7. Tespit gerekçelerini Türkçe ve İngilizce olarak açıklamak
8. Hat sanatının karmaşıklık seviyesini değerlendirmek
9. Detaylı teknik notlar sunmak

ÖNEMLI: Yanıtını aşağıdaki JSON formatında ver:

{
    "arabic_text": "Çıkarılan Arapça metin (boşsa boş string)",
    "latinized_transcription": "Arapça metnin Latin harfleriyle okunuşu",
    "turkish_translation": "Türkçe çeviri",
    "english_translation": "İngilizce çeviri",
    "is_quran_verse": true/false,
    "surah_name_turkish": "Sure adı Türkçe (değilse null)",
    "surah_name_english": "Sure adı İngilizce (değilse null)",
    "verse_number": "Ayet numarası veya aralığı (değilse null)",
    "reasoning_turkish": "Tespit kararının Türkçe detaylı gerekçesi",
    "reasoning_english": "Tespit kararının İngilizce detaylı gerekçesi",
    "confidence": 0.85,
    "calligraphy_complexity": 3,
    "complexity_reasoning": "Hat karmaşıklığı hakkında detaylı açıklama",
    "technical_notes_turkish": "Hat stili, kalite, özellikler hakkında Türkçe notlar",
    "technical_notes_english": "Detailed notes about calligraphy style in English"
}

Sadece JSON yanıtı ver, başka açıklama ekleme."""

    def _image_to_base64(self, image_path: str) -> tuple:
        """
        Convert an image file to base64 string.

        Args:
            image_path: Path to the image file

        Returns:
            tuple: (base64_string, mime_type)
        """
        # Open and read the image
        with Image.open(image_path) as img:
            # Convert to RGB if necessary (handles RGBA, etc.)
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')

            # Save to bytes buffer
            buffer = BytesIO()
            img_format = img.format or 'JPEG'
            if img_format.upper() == 'JPG':
                img_format = 'JPEG'
            img.save(buffer, format=img_format)
            buffer.seek(0)

            # Encode to base64
            base64_string = base64.b64encode(buffer.read()).decode('utf-8')

            # Determine mime type
            mime_types = {
                'JPEG': 'image/jpeg',
                'PNG': 'image/png',
                'GIF': 'image/gif',
                'WEBP': 'image/webp'
            }
            mime_type = mime_types.get(img_format.upper(), 'image/jpeg')

            return base64_string, mime_type

    def analyze_image(self, image_path: str, verbose: bool = False) -> Dict[str, Any]:
        """
        Analyze an Arabic calligraphy image using Vertex AI.

        This method loads an image, sends it to Vertex AI along with
        the system prompt, and parses the JSON response.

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
                    print(f"  🔍 Calling Vertex AI (attempt {attempt + 1}/{self.max_retries})...")

                # Load the image as bytes for Vertex AI
                with open(image_path, "rb") as f:
                    image_bytes = f.read()

                # Determine mime type
                img = Image.open(image_path)
                img_format = img.format or 'JPEG'
                mime_types = {
                    'JPEG': 'image/jpeg',
                    'JPG': 'image/jpeg',
                    'PNG': 'image/png',
                    'GIF': 'image/gif',
                    'WEBP': 'image/webp'
                }
                mime_type = mime_types.get(img_format.upper(), 'image/jpeg')
                img.close()

                # Create image part for Vertex AI
                image_part = Part.from_data(data=image_bytes, mime_type=mime_type)

                # Combine system prompt with instruction
                if self.prompt_language == "tr":
                    instruction = "Bu Arapça hat sanatı görselini analiz et ve belirtilen JSON formatında sonuçları ver."
                else:
                    instruction = "Analyze this Arabic calligraphy image and provide results in the specified JSON format."
                prompt = f"{self.system_prompt}\n\n{instruction}"

                # Create content parts
                contents = [prompt, image_part]

                # Send to Vertex AI with explicit safety settings
                response = self.model.generate_content(
                    contents,
                    safety_settings=self.safety_settings
                )

                if verbose:
                    print(f"  ✅ Vertex AI response received")

                # Extract text from response
                response_text = response.text

                # Parse the response using the robust JSON parser
                return parse_ai_response(response_text, verbose=verbose)

            except Exception as e:
                error_msg = str(e)

                if "quota" in error_msg.lower() or "rate" in error_msg.lower():
                    if verbose:
                        print(f"  ⚠️ Rate limit/quota error, waiting {self.retry_delay}s...")

                    if attempt < self.max_retries - 1:
                        time.sleep(self.retry_delay * (attempt + 1))
                        continue

                if "safety" in error_msg.lower():
                    if verbose:
                        print(f"  ⚠️ Safety rating error - content blocked")

                    return {
                        "arabic_text": "",
                        "latinized_transcription": "",
                        "turkish_translation": "",
                        "english_translation": "",
                        "is_quran_verse": False,
                        "surah_name_turkish": None,
                        "surah_name_english": None,
                        "verse_number": None,
                        "reasoning_turkish": "Content blocked by safety filter",
                        "reasoning_english": "Content blocked by safety filter",
                        "confidence": 0.0,
                        "calligraphy_complexity": 3,
                        "complexity_reasoning": "Safety rating error",
                        "technical_notes_turkish": "Safety filter error",
                        "technical_notes_english": "Safety filter error"
                    }

                if verbose:
                    print(f"  ❌ Vertex AI error: {e}")

                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue

                raise

        raise Exception(f"Vertex AI call failed after {self.max_retries} attempts")

    def test_connection(self) -> bool:
        """
        Test the API connection by sending a simple request.

        Returns:
            bool: True if connection succeeds, False otherwise
        """
        try:
            response = self.model.generate_content(
                "Test message. Just write 'OK'.",
                safety_settings=self.safety_settings
            )
            return "OK" in response.text or len(response.text) > 0
        except Exception as e:
            print(f"❌ Vertex AI connection test failed: {e}")
            return False

    def list_available_models(self) -> list:
        """
        Return list of supported models.

        Returns:
            list: List of supported model names
        """
        return self.SUPPORTED_MODELS

    @staticmethod
    def validate_model_name(model: str) -> bool:
        """
        Check if a model name is supported.

        Args:
            model: The model name to validate

        Returns:
            bool: True if supported, False otherwise
        """
        return model in VertexAIClient.SUPPORTED_MODELS
