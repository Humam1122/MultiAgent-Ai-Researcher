"""
LLM Model Factory for Multi-Provider Support
Uses LangChain 1.x init_chat_model for dynamic provider loading.
Supports switching providers via ACTIVE_PROVIDER and ACTIVE_MODEL env vars.
No code changes needed to add new models/providers.
"""

import os
from typing import Any, Dict, Optional
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)

load_dotenv()

# Supported providers and their default models (as of June 2026)
PROVIDER_MODELS: Dict[str, Dict[str, str]] = {
    "groq": {
        "default": "qwen/qwen3-32b",
        "models": [
            "qwen/qwen3-32b",
            "llama-3.1-8b-instant",
            "deepseek-r1-distill-llama-70b",
            "qwen-qwq-32b"
        ],
        "provider": "groq"
    },
    "openai": {
        "default": "gpt-4o",
        "models": [
            "gpt-4o",
            "gpt-4.1",
            "gpt-4.1-mini"
        ],
        "provider": "openai"
    },
    "gemini": {
        "default": "gemini-2.5-flash",
        "models": [
            "gemini-2.5-flash",
            "gemini-2.5-pro"
        ],
        "provider": "google_genai"
    },
    "mistral": {
        "default": "mistral-large",
        "models": [
            "mistral-large",
            "mistral-medium"
        ],
        "provider": "mistralai"
    },
    "anthropic": {
        "default": "claude-sonnet-4",
        "models": [
            "claude-sonnet-4",
            "claude-opus-4"
        ],
        "provider": "anthropic"
    },
    "openrouter": {
        "default": "nvidia/nemotron-3-ultra-550b-a55b:free",
        "models": [
            "nvidia/nemotron-3-ultra-550b-a55b:free",
            "openai/gpt-4o",
            "anthropic/claude-sonnet-4",
            "x-ai/grok-4.1-fast:free",
            "openai/gpt-5.1",
            "mistralai/mistral-7b-instruct:free"
        ],
        "provider": "openrouter"
    }
}

class ModelFactory:
    """
    Factory for creating and managing LLM instances.
    Dynamically loads models based on environment configuration.
    """
    
    _instance: Optional['ModelFactory'] = None
    _current_model: Optional[BaseChatModel] = None
    _current_provider: Optional[str] = None
    _current_model_name: Optional[str] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._load_from_env()
    
    def _load_from_env(self) -> None:
        """Load configuration from environment variables."""
        self.active_provider = os.getenv("ACTIVE_PROVIDER", "groq").lower()
        self.active_model = os.getenv("ACTIVE_MODEL", None)
        
        if self.active_provider not in PROVIDER_MODELS:
            logger.warning(f"Provider {self.active_provider} not supported. Falling back to groq.")
            self.active_provider = "groq"
        
        if not self.active_model:
            self.active_model = PROVIDER_MODELS[self.active_provider]["default"]
        
        logger.info(f"ModelFactory initialized with provider: {self.active_provider}, model: {self.active_model}")
    
    def get_model(
        self, 
        provider: Optional[str] = None, 
        model_name: Optional[str] = None,
        temperature: float = 0.0,
        **kwargs: Any
    ) -> BaseChatModel:
        """
        Get or create a chat model instance.
        
        Args:
            provider: Override provider (e.g., 'groq', 'openai')
            model_name: Override model name
            temperature: Sampling temperature
            **kwargs: Additional model parameters
            
        Returns:
            Initialized BaseChatModel instance
        """
        provider = provider or self.active_provider
        model_name = model_name or self.active_model
        
        if provider not in PROVIDER_MODELS:
            raise ValueError(f"Unsupported provider: {provider}. Supported: {list(PROVIDER_MODELS.keys())}")
        
        provider_config = PROVIDER_MODELS[provider]
        model_provider = provider_config["provider"]
        
        # Validate model name
        if model_name not in provider_config["models"] and model_name != provider_config["default"]:
            logger.warning(f"Model {model_name} not in recommended list for {provider}. Proceeding anyway.")
        
        try:
            model = init_chat_model(
                model=model_name,
                model_provider=model_provider,
                temperature=temperature,
                api_key=self._get_api_key(provider),
                **kwargs
            )
            
            self._current_model = model
            self._current_provider = provider
            self._current_model_name = model_name
            
            logger.info(f"Successfully initialized model: {model_name} via {provider}")
            return model
            
        except Exception as e:
            logger.error(f"Failed to initialize model {model_name} for {provider}: {str(e)}")
            # Try falling back to a known stable model for this provider
            stable_models = {
                "groq": "llama-3.3-70b-versatile",
                "openai": "gpt-4o",
                "gemini": "gemini-2.5-flash",
                "mistral": "mistral-large",
                "anthropic": "claude-sonnet-4",
                "openrouter": "nvidia/nemotron-3-ultra-550b-a55b:free"
            }
            fallback_model = stable_models.get(provider)
            if fallback_model and model_name != fallback_model:
                logger.info(f"Falling back to stable model {fallback_model} for {provider}")
                try:
                    return self.get_model(provider=provider, model_name=fallback_model, temperature=temperature, **kwargs)
                except Exception as fallback_err:
                    logger.error(f"Fallback model {fallback_model} also failed: {str(fallback_err)}")
            
            # If everything else fails, try falling back to Groq default
            if provider != "groq":
                logger.info("Falling back to Groq default model")
                try:
                    return self.get_model(provider="groq", model_name="llama-3.3-70b-versatile", temperature=temperature, **kwargs)
                except Exception:
                    pass
            raise
    
    def _get_api_key(self, provider: str) -> Optional[str]:
        """Retrieve API key for the given provider."""
        key_mapping = {
            "groq": "GROQ_API_KEY",
            "openai": "OPENAI_API_KEY",
            "gemini": "GOOGLE_API_KEY",
            "mistral": "MISTRAL_API_KEY",
            "anthropic": "ANTHROPIC_API_KEY",
            "openrouter": "OPENROUTER_API_KEY"
        }
        
        env_key = key_mapping.get(provider)
        if env_key:
            api_key = os.getenv(env_key)
            if not api_key:
                logger.warning(f"No API key found for {provider} in environment variable {env_key}")
            return api_key
        return None
    
    def switch_provider(self, provider: str, model_name: Optional[str] = None) -> BaseChatModel:
        """
        Switch to a different provider/model at runtime.
        Useful for testing or dynamic routing.
        """
        self.active_provider = provider.lower()
        if model_name:
            self.active_model = model_name
        else:
            self.active_model = PROVIDER_MODELS[self.active_provider]["default"]
        
        return self.get_model()
    
    @property
    def current_model(self) -> Optional[BaseChatModel]:
        return self._current_model
    
    @property
    def current_config(self) -> Dict[str, str]:
        return {
            "provider": self._current_provider or self.active_provider,
            "model": self._current_model_name or self.active_model
        }
    
    def list_available_models(self, provider: Optional[str] = None) -> Dict[str, list]:
        """List all supported models grouped by provider."""
        if provider:
            if provider in PROVIDER_MODELS:
                return {provider: PROVIDER_MODELS[provider]["models"]}
            return {}
        return {p: config["models"] for p, config in PROVIDER_MODELS.items()}


# Singleton instance
model_factory = ModelFactory()

def get_llm(
    provider: Optional[str] = None, 
    model_name: Optional[str] = None,
    temperature: float = 0.0,
    **kwargs: Any
) -> BaseChatModel:
    """
    Convenience function to get LLM instance.
    Uses the singleton ModelFactory.
    """
    return model_factory.get_model(provider, model_name, temperature, **kwargs)