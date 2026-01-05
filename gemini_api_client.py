"""
Gemini API Client Module

This module provides a client class for communicating with Google's Gemini API
to analyze Arabic calligraphy images. It handles image processing, API requests,
response parsing, and error handling.

The client supports multiple Gemini models and includes features like:
- Automatic retry on rate limit errors
- Safety settings configuration for religious content
- JSON response parsing with fallback handling
- Configurable generation parameters

Author: HatVision Project
Version: 1.0.0
"""

import os
import json
import time
import re
from typing import Dict, Any, Optional
from pathlib import Path
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
from PIL import Image
from dotenv import load_dotenv
from json_parser import parse_ai_response

# Load environment variables from .env file
# This allows secure storage of API keys outside the codebase
load_dotenv()


class GeminiAPIClient:
    """
    Client class for communicating with Google Gemini API.

    This class provides methods to analyze Arabic calligraphy images using
    Google's Gemini vision models. It handles the complete workflow from
    image loading to response parsing.

    Attributes:
        SUPPORTED_MODELS (list): List of supported Gemini model identifiers
        model_name (str): Currently configured model name
        max_tokens (int): Maximum tokens for API response
        temperature (float): Creativity level for generation (0-2)
        max_retries (int): Number of retry attempts on failure
        retry_delay (int): Delay between retries in seconds
        generation_config (dict): Configuration for content generation
        safety_settings (dict): Safety filter configuration
        model: Initialized GenerativeModel instance
        system_prompt (str): System instruction for the model

    Example:
        >>> client = GeminiAPIClient(model="gemini-1.5-pro")
        >>> result = client.analyze_image("calligraphy.jpg", verbose=True)
        >>> print(result['arabic_text'])
    """

    # List of supported Gemini models that can handle vision tasks
    # These models are capable of processing both text and image inputs
    SUPPORTED_MODELS = [
        "gemini-3-pro-preview",    # Latest preview model with enhanced capabilities
        "gemini-2.5-pro",          # Stable production model
        "gemini-2.0-flash-exp",    # Fast experimental model
        "gemini-1.5-pro",          # Balanced performance model
        "gemini-1.5-flash",        # Fast and economical option
        "gemini-1.0-pro-vision"    # Legacy vision-specific model
    ]

    def __init__(
        self,
        model: str = "gemini-1.5-pro",
        max_tokens: int = 4000,
        temperature: float = 0.3,
        max_retries: int = 3,
        retry_delay: int = 2,
        prompt_language: str = "en"
    ):
        """
        Initialize the Gemini API client with specified configuration.

        Sets up the API connection, configures generation parameters,
        and initializes safety settings appropriate for analyzing
        religious calligraphy content.

        Args:
            model: Gemini model identifier to use for analysis.
                   Must be one of SUPPORTED_MODELS.
            max_tokens: Maximum number of tokens in the API response.
                       Higher values allow more detailed responses.
            temperature: Controls randomness in generation (0-2).
                        Lower values produce more consistent results.
            max_retries: Number of retry attempts on transient failures.
            retry_delay: Base delay in seconds between retry attempts.
                        Actual delay increases with each attempt.
            prompt_language: Language for system prompt ("en" for English,
                           "tr" for Turkish). Default: "en" (English).

        Raises:
            ValueError: If GOOGLE_API_KEY environment variable is not set.

        Example:
            >>> client = GeminiAPIClient(
            ...     model="gemini-1.5-pro",
            ...     max_tokens=4000,
            ...     temperature=0.3
            ... )
        """
        # Retrieve API key from environment variables
        # This keeps sensitive credentials out of the source code
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY not found. "
                "Create a .env file and add your Google API key."
            )

        # Configure the Google Generative AI library with our API key
        # This must be done before creating any model instances
        genai.configure(api_key=api_key)

        # Store configuration parameters as instance attributes
        self.model_name = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.prompt_language = prompt_language

        # Configure generation parameters
        # These control how the model generates responses
        self.generation_config = {
            "temperature": self.temperature,  # Controls response randomness
            "top_p": 0.95,                    # Nucleus sampling threshold
            "top_k": 40,                       # Top-k sampling parameter
            "max_output_tokens": self.max_tokens,  # Maximum response length
        }

        # Configure safety settings to allow religious content analysis
        # We set all harm categories to BLOCK_NONE because:
        # 1. Quranic verses and Islamic text are legitimate religious content
        # 2. Calligraphy analysis requires processing Arabic religious text
        # 3. Default safety filters may incorrectly block valid content
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
        }

        # Create the GenerativeModel instance with our configuration
        # This model will be used for all subsequent API calls
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )

        # Load the system prompt that instructs the model how to analyze images
        # Language can be selected via prompt_language parameter
        self.system_prompt = self._get_system_prompt(self.prompt_language)

    def _get_system_prompt(self, language: str = "en") -> str:
        """
        Returns the system prompt for Arabic calligraphy analysis.

        The prompt can be in English (default) or Turkish based on user preference.
        Both prompts generate proper Turkish output fields as required.

        Args:
            language: Prompt language - "en" for English (default), "tr" for Turkish

        The prompt includes detailed instructions for:
        - Arabic text extraction
        - Transliteration to Latin characters
        - Translation to Turkish and English
        - Quran verse identification
        - Confidence score calculation
        - Calligraphy complexity assessment

        Returns:
            str: The complete system prompt in the selected language

        Note:
            Both English and Turkish prompts generate correct Turkish output fields.
            The Turkish fields (turkish_translation, surah_name_turkish, etc.)
            will be properly generated regardless of prompt language.
        """
        if language == "tr":
            # Turkish system prompt (legacy, for users who prefer Turkish prompts)
            return self._get_turkish_system_prompt()
        else:
            # English system prompt (default, recommended)
            return self._get_english_system_prompt()

    def _get_english_system_prompt(self) -> str:
        """
        Returns the English system prompt for Arabic calligraphy analysis.

        This is the default and recommended prompt. It instructs the AI in English
        while ensuring proper Turkish output for designated Turkish fields.

        Returns:
            str: The complete system prompt in English
        """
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

EXAMPLE SCORES:
- 0.95-1.00: Perfect - Text completely readable, exact match with known verse, surah/verse certain
- 0.80-0.94: High - Text clear, strong match, minor uncertainties possible
- 0.60-0.79: Medium - Text readable but some uncertainties exist
- 0.40-0.59: Low-Medium - Partial reading, weak match
- 0.20-0.39: Low - Text difficult to read, uncertain match
- 0.00-0.19: Very Low - Text unreadable or no match at all

When detecting Quran verses:
- Check if the text exactly appears in the Quran
- If there are minor differences, note them and lower the confidence
- Definitively identify which surah and verse it is from
- If unsure, set is_quran_verse: false and give low confidence

CALLIGRAPHY COMPLEXITY (calligraphy_complexity) EVALUATION - VERY IMPORTANT:
The calligraphy_complexity value must be an INTEGER between 1 and 5.
Evaluate each image objectively and consistently according to these criteria:

EVALUATION CRITERIA:
- Writing Style: standard / stylized / heavily stylized
- Ornamentation Density: none / light / medium / heavy / very heavy
- Composition and Layout: straight / distorted / geometric / abstract
- Readability: high / medium / low / very low
- Textual Integrity: complete verse / partial verse / word group / abstract form

COMPLEXITY LEVELS:

1 - VERY LOW:
   - Clear, legible standard calligraphy writing
   - Complete verse or complete text
   - No ornamentation or negligible level
   - Straight and traditional layout

2 - LOW:
   - Largely legible writing
   - Light stylization or minimal ornamentation
   - Text integrity preserved
   - Minor artistic touches in layout

3 - MEDIUM:
   - Noticeably stylized writing
   - Partial verse or text
   - Medium level ornamentation
   - Controlled distortions in composition
   - Readability somewhat reduced

4 - HIGH:
   - Heavy ornamentation and decorative elements
   - Letters overlapping in places
   - Geometric or unusual composition
   - Readability significantly reduced
   - Textual integrity partially compromised

5 - VERY HIGH:
   - Extremely heavy ornamentation
   - Letters significantly intertwined
   - Geometric, abstract or experimental layout
   - Readability very low
   - Textual integrity largely lost

In the complexity_reasoning field, PROVIDE:
- Writing style assessment
- Ornamentation density
- Composition structure
- Readability level
- Textual integrity status

IMPORTANT NOTES FOR TURKISH OUTPUT FIELDS:
- turkish_translation: MUST be written in Turkish language
- surah_name_turkish: MUST be the Turkish name (e.g., "Fatiha", "Bakara", "İhlas")
- reasoning_turkish: MUST be written in Turkish language
- technical_notes_turkish: MUST be written in Turkish language

Only provide JSON response, do not add any other explanation."""

    def _get_turkish_system_prompt(self) -> str:
        """
        Returns the Turkish system prompt for Arabic calligraphy analysis.

        This is the legacy Turkish prompt for users who prefer Turkish instructions.

        Returns:
            str: The complete system prompt in Turkish
        """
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
    "latinized_transcription": "Arapça metnin Latin harfleriyle okunuşu (örn: Bismillahirrahmanirrahim)",
    "turkish_translation": "Türkçe çeviri (boşsa boş string)",
    "english_translation": "İngilizce çeviri (boşsa boş string)",
    "is_quran_verse": true/false,
    "surah_name_turkish": "Sure adı Türkçe (değilse null, örn: Fatiha)",
    "surah_name_english": "Sure adı İngilizce (değilse null, örn: Al-Fatiha)",
    "verse_number": "Ayet numarası veya aralığı (değilse null)",
    "reasoning_turkish": "Tespit kararının Türkçe detaylı gerekçesi",
    "reasoning_english": "Tespit kararının İngilizce detaylı gerekçesi",
    "confidence": 0.85,
    "calligraphy_complexity": 3,
    "complexity_reasoning": "Hat karmaşıklığı hakkında detaylı açıklama",
    "technical_notes_turkish": "Hat stili, kalite, özellikler hakkında Türkçe detaylı notlar",
    "technical_notes_english": "Detailed notes about calligraphy style, quality, features in English"
}

GÜVEN SKORU (confidence) HESAPLAMA - ÇOK ÖNEMLİ:
confidence değeri 0.00 ile 1.00 arasında bir SAYISAL değer olmalıdır.
Skoru hesaplarken şu kriterleri MUTLAKA değerlendir:

1. METİN OKUNURLUĞU (0-0.25 puan):
   - Metin tamamen net okunuyor: +0.25
   - Metin çoğunlukla okunuyor: +0.15-0.20
   - Metin kısmen okunuyor: +0.05-0.10
   - Metin zor okunuyor: +0.00-0.05

2. KURAN AYETİ EŞLEŞMESİ (0-0.35 puan):
   - Metin bilinen bir ayetle TAM eşleşiyor: +0.35
   - Metin ayetle BÜYÜK ORANDA eşleşiyor (küçük farklılıklar): +0.20-0.30
   - Metin ayetle KISMEN eşleşiyor: +0.10-0.15
   - Eşleşme bulunamadı veya belirsiz: +0.00

3. SURE/AYET TESPİTİ (0-0.25 puan):
   - Sure ve ayet numarası KESİN tespit edildi: +0.25
   - Sure tespit edildi, ayet numarası belirsiz: +0.15
   - Olası sure/ayet var ama kesin değil: +0.05-0.10
   - Tespit edilemedi: +0.00

4. GÖRSEL KALİTESİ (0-0.15 puan):
   - Yüksek çözünürlük, net görüntü: +0.15
   - Orta kalite: +0.08-0.12
   - Düşük kalite, bulanık: +0.00-0.05

ÖRNEK SKORLAR:
- 0.95-1.00: Mükemmel - Metin tamamen okunuyor, bilinen ayetle tam eşleşiyor, sure/ayet kesin
- 0.80-0.94: Yüksek - Metin net, eşleşme güçlü, küçük belirsizlikler olabilir
- 0.60-0.79: Orta - Metin okunuyor ama bazı belirsizlikler var
- 0.40-0.59: Düşük-Orta - Kısmi okuma, eşleşme zayıf
- 0.20-0.39: Düşük - Metin zor okunuyor, eşleşme belirsiz
- 0.00-0.19: Çok Düşük - Metin okunamıyor veya hiç eşleşme yok

Kuran ayeti tespiti yaparken:
- Metnin tam olarak Kuran'da geçip geçmediğini kontrol et
- Küçük farklılıklar varsa bunları belirt ve confidence'ı düşür
- Hangi sure ve ayetten olduğunu kesin olarak tespit et
- Emin değilsen is_quran_verse: false yap ve düşük confidence ver

HAT KARMAŞIKLIĞI (calligraphy_complexity) DEĞERLENDİRMESİ - ÇOK ÖNEMLİ:
calligraphy_complexity değeri 1 ile 5 arasında bir TAM SAYI olmalıdır.
Her görseli aşağıdaki kriterlere göre objektif ve tutarlı biçimde değerlendir:

DEĞERLENDİRME KRİTERLERİ:
- Yazı Stili: standart / stilize / aşırı stilize
- Süsleme Yoğunluğu: yok / az / orta / yoğun / aşırı yoğun
- Kompozisyon ve Yerleşim: düz / bozulmuş / geometrik / soyut
- Okunabilirlik: yüksek / orta / düşük / çok düşük
- Metinsel Bütünlük: tam ayet / kısmi ayet / kelime grubu / soyut form

KARMAŞIKLIK SEVİYELERİ:

1 - ÇOK DÜŞÜK:
   - Net, açık ve kolay okunabilir standart hat yazısı
   - Tam ayet veya tam metin
   - Süsleme yok veya ihmal edilebilir düzeyde
   - Düz ve geleneksel yerleşim

2 - DÜŞÜK:
   - Büyük ölçüde okunaklı yazı
   - Hafif stilizasyon veya minimal süsleme
   - Metin bütünlüğü korunmuş
   - Yerleşimde küçük sanatsal dokunuşlar

3 - ORTA:
   - Belirgin şekilde stilize edilmiş yazı
   - Kısmi ayet veya metin
   - Orta düzey süsleme
   - Kompozisyonda kontrollü bozulmalar
   - Okunabilirlik kısmen azalmış

4 - YÜKSEK:
   - Yoğun süsleme ve dekoratif öğeler
   - Harflerin yer yer üst üste binmesi
   - Geometrik veya alışılmadık kompozisyon
   - Okunabilirlik belirgin biçimde düşmüş
   - Metinsel bütünlük kısmen bozulmuş

5 - ÇOK YÜKSEK:
   - Aşırı yoğun ornamentasyon
   - Harflerin belirgin şekilde iç içe geçmesi
   - Geometrik, soyut veya deneysel yerleşim
   - Okunabilirlik çok düşük
   - Metinsel bütünlük büyük ölçüde kaybolmuş

complexity_reasoning alanında şu bilgileri VER:
- Yazı stili değerlendirmesi
- Süsleme yoğunluğu
- Kompozisyon yapısı
- Okunabilirlik düzeyi
- Metinsel bütünlük durumu

Sadece JSON yanıtı ver, başka açıklama ekleme."""

    def analyze_image(self, image_path: str, verbose: bool = False) -> Dict[str, Any]:
        """
        Analyze an Arabic calligraphy image using Gemini API.

        This method loads an image, sends it to the Gemini API along with
        the system prompt, and parses the JSON response. It includes
        automatic retry logic for handling transient failures.

        Args:
            image_path: Absolute or relative path to the image file.
                       Supported formats: JPEG, PNG, WebP, GIF.
            verbose: If True, prints detailed progress messages
                    during the analysis process.

        Returns:
            dict: Analysis results containing:
                - arabic_text: Extracted Arabic text
                - latinized_transcription: Latin alphabet transliteration
                - turkish_translation: Turkish translation
                - english_translation: English translation
                - is_quran_verse: Boolean indicating if text is Quranic
                - surah_name_turkish: Surah name in Turkish (or None)
                - surah_name_english: Surah name in English (or None)
                - verse_number: Verse number or range (or None)
                - reasoning_turkish: Turkish explanation of identification
                - reasoning_english: English explanation of identification
                - confidence: Confidence score (0.0 to 1.0)
                - calligraphy_complexity: Complexity level (1 to 5)
                - complexity_reasoning: Explanation of complexity rating
                - technical_notes_turkish: Turkish technical notes
                - technical_notes_english: English technical notes

        Raises:
            Exception: If all retry attempts fail

        Example:
            >>> result = client.analyze_image("calligraphy.jpg", verbose=True)
            >>> print(f"Arabic: {result['arabic_text']}")
            >>> print(f"Is Quran: {result['is_quran_verse']}")
        """
        # Attempt the API call with retry logic
        for attempt in range(self.max_retries):
            try:
                # Log the attempt if verbose mode is enabled
                if verbose:
                    print(f"  🔍 Calling Gemini API (attempt {attempt + 1}/{self.max_retries})...")

                # Load the image file using PIL
                # PIL handles various image formats automatically
                image = Image.open(image_path)

                # Combine system prompt with the analysis instruction
                # The instruction language matches the system prompt language
                if self.prompt_language == "tr":
                    instruction = "Bu Arapça hat sanatı görselini analiz et ve belirtilen JSON formatında sonuçları ver."
                else:
                    instruction = "Analyze this Arabic calligraphy image and provide results in the specified JSON format."
                prompt = f"{self.system_prompt}\n\n{instruction}"

                # Send the prompt and image to Gemini API
                # stream=False ensures we get the complete response at once
                response = self.model.generate_content(
                    [prompt, image],
                    stream=False
                )

                # Log successful response if verbose
                if verbose:
                    print(f"  ✅ Gemini API response received")

                # Extract the text content from the response
                response_text = response.text

                # Parse the response using the robust JSON parser
                return parse_ai_response(response_text, verbose=verbose)

            except Exception as e:
                # Handle various types of API errors
                error_msg = str(e)

                # Check for rate limit or quota errors
                # These are transient and may succeed on retry
                if "quota" in error_msg.lower() or "rate" in error_msg.lower():
                    if verbose:
                        print(f"  ⚠️ Rate limit/quota error, waiting {self.retry_delay}s...")

                    # Retry with exponential backoff
                    if attempt < self.max_retries - 1:
                        time.sleep(self.retry_delay * (attempt + 1))
                        continue

                # Check for safety filter blocks
                # These typically won't succeed on retry
                if "safety" in error_msg.lower():
                    if verbose:
                        print(f"  ⚠️ Safety rating error - content blocked")

                    # Return error result for safety-blocked content
                    return {
                        "arabic_text": "",
                        "latinized_transcription": "",
                        "turkish_translation": "",
                        "english_translation": "",
                        "is_quran_verse": False,
                        "surah_name_turkish": None,
                        "surah_name_english": None,
                        "verse_number": None,
                        "reasoning_turkish": "Content blocked by Gemini safety filter",
                        "reasoning_english": "Content blocked by Gemini safety filter",
                        "confidence": 0.0,
                        "calligraphy_complexity": 3,
                        "complexity_reasoning": "Safety rating error - unable to analyze",
                        "technical_notes_turkish": "Safety filter error",
                        "technical_notes_english": "Safety filter error"
                    }

                # Log other errors if verbose
                if verbose:
                    print(f"  ❌ Gemini API error: {e}")

                # Retry for other transient errors
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue

                # Re-raise if all retries exhausted
                raise

        # All retry attempts failed
        raise Exception(f"Gemini API call failed after {self.max_retries} attempts")

    def test_connection(self) -> bool:
        """
        Test the API connection by sending a simple request.

        This method sends a minimal test request to verify that:
        1. The API key is valid
        2. The model is accessible
        3. The network connection is working

        Returns:
            bool: True if the connection test succeeds, False otherwise

        Example:
            >>> if client.test_connection():
            ...     print("API connection successful!")
            ... else:
            ...     print("API connection failed!")
        """
        try:
            # Send a simple text-only request to test connectivity
            response = self.model.generate_content("Test message. Just write 'OK'.")

            # Check if we got a valid response
            return "OK" in response.text or len(response.text) > 0

        except Exception as e:
            # Log the error and return False
            print(f"❌ Gemini API connection test failed: {e}")
            return False

    def list_available_models(self) -> list:
        """
        Retrieve a list of available Gemini models.

        Queries the Gemini API to get a list of all available models,
        filtered to only include those that support vision/image input.
        Falls back to the predefined SUPPORTED_MODELS list if the API
        query fails.

        Returns:
            list: List of model name strings that support vision tasks

        Example:
            >>> models = client.list_available_models()
            >>> for model in models:
            ...     print(model)
        """
        try:
            # Query the API for available models
            models = genai.list_models()

            # Filter to only vision-capable models
            # Vision models typically have 'vision' in name or are 1.5+
            vision_models = [
                m.name for m in models
                if 'vision' in m.name.lower() or 'gemini-1.5' in m.name or 'gemini-2' in m.name
            ]
            return vision_models

        except Exception as e:
            # Fall back to predefined list on error
            print(f"⚠️ Could not retrieve model list: {e}")
            return self.SUPPORTED_MODELS

    @staticmethod
    def validate_api_key(api_key: Optional[str]) -> bool:
        """
        Validate the format of a Google API key.

        Performs basic format validation to check if the provided
        string looks like a valid Google API key. This does not
        verify that the key is actually valid with Google's servers.

        Args:
            api_key: The API key string to validate, or None

        Returns:
            bool: True if the key format appears valid, False otherwise

        Note:
            Google API keys typically start with "AIza" and are
            at least 30 characters long.

        Example:
            >>> if GeminiAPIClient.validate_api_key(key):
            ...     print("Key format is valid")
        """
        # Check for None or empty string
        if not api_key:
            return False

        # Google API keys typically start with "AIza"
        if not api_key.startswith("AIza"):
            return False

        # Keys should be at least 30 characters
        if len(api_key) < 30:
            return False

        return True

    @staticmethod
    def validate_model_name(model: str) -> bool:
        """
        Check if a model name is in the supported models list.

        Validates that the provided model name is one of the
        officially supported Gemini models for this client.

        Args:
            model: The model name string to validate

        Returns:
            bool: True if the model is supported, False otherwise

        Example:
            >>> if GeminiAPIClient.validate_model_name("gemini-1.5-pro"):
            ...     print("Model is supported")
        """
        return model in GeminiAPIClient.SUPPORTED_MODELS
