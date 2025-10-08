from typing import Optional

try:
	from deep_translator import GoogleTranslator  # type: ignore
	_HAS_DT = True
except Exception:
	_HAS_DT = False


class Translator:
	def __init__(self, provider: str = "none", api_key: Optional[str] = None):
		self.provider = provider
		self.api_key = api_key

	def translate(self, text: str, target_lang: str = "ko") -> str:
		if not text:
			return ""
		if self.provider == "none":
			return text
		if self.provider == "google":
			return self._google_translate(text, target_lang)
		if self.provider == "deepl":
			return self._deepl_translate(text, target_lang)
		if self.provider == "openai":
			return self._openai_translate(text, target_lang)
		raise ValueError(f"Unsupported translation provider: {self.provider}")

	def _google_translate(self, text: str, target_lang: str) -> str:
		if not _HAS_DT:
			raise RuntimeError("deep-translator is not installed")
		return GoogleTranslator(target=target_lang).translate(text)

	def _deepl_translate(self, text: str, target_lang: str) -> str:
		raise NotImplementedError("Provide DEEPL_API_KEY and implement.")

	def _openai_translate(self, text: str, target_lang: str) -> str:
		raise NotImplementedError("Provide OPENAI_API_KEY and implement.")
