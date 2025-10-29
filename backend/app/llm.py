"""
Lightweight wrapper to optionally load a local Flan-T5 model for generation.
This module tries to import transformers and load a small instruction-tuned model
('google/flan-t5-small') lazily. If loading fails (ImportError, MemoryError,
or other exceptions), the LLM is marked unavailable and the rest of the app
continues to run using the TF-IDF fallback.

Usage:
    from .llm import LLM_AVAILABLE, generate_llm_response
    if LLM_AVAILABLE:
        out = generate_llm_response(prompt)

Notes:
- The model is optional and may require installing `transformers` and `torch`.
- Loading happens on first generation call to avoid heavy startup costs.
"""
from typing import Optional
import threading
import logging

logger = logging.getLogger("backend.llm")
logger.addHandler(logging.NullHandler())

LLM_AVAILABLE = False
_model = None
_tokenizer = None
_pipeline = None
_lock = threading.Lock()


def _ensure_model_loaded():
    """Attempt to import and load the model/tokenizer and a generation pipeline.
    Returns True if the model is available, False otherwise.
    """
    global LLM_AVAILABLE, _model, _tokenizer, _pipeline
    with _lock:
        if LLM_AVAILABLE:
            return True
        try:
            logger.info("LLM loader: attempting to import transformers and load model...")
            # Import lazily to avoid hard dependency at module import time
            from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline

            model_name = "google/flan-t5-small"
            # load tokenizer and model (small model is chosen for low resource use)
            _tokenizer = AutoTokenizer.from_pretrained(model_name)
            _model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
            # create a text2text-generation pipeline
            _pipeline = pipeline("text2text-generation", model=_model, tokenizer=_tokenizer, device=-1)  # cpu
            LLM_AVAILABLE = True
            logger.info("LLM loader: model loaded successfully")
            return True
        except MemoryError as me:
            # model too large for environment
            LLM_AVAILABLE = False
            logger.exception("LLM loader: MemoryError while loading model: %s", me)
            return False
        except Exception as e:
            # any import or model loading issue: mark unavailable
            LLM_AVAILABLE = False
            logger.exception("LLM loader: Exception while loading model: %s", e)
            return False


def generate_llm_response(prompt: str, max_length: int = 128, num_return_sequences: int = 1, **kwargs) -> Optional[str]:
    """Generate a response for the given prompt using the loaded model.

    Returns the generated string, or None if model is not available or generation failed.
    """
    if not _ensure_model_loaded():
        logger.debug("generate_llm_response called but LLM not available")
        return None
    try:
        # The pipeline returns a list of dicts with 'generated_text'
        outs = _pipeline(prompt, max_length=max_length, num_return_sequences=num_return_sequences, **kwargs)
        if isinstance(outs, list) and len(outs) > 0:
            logger.debug("LLM generation produced output list; returning first generated_text")
            return outs[0].get("generated_text")
        # fallback if structure differs
        if isinstance(outs, dict) and "generated_text" in outs:
            logger.debug("LLM generation produced dict output; returning generated_text")
            return outs["generated_text"]
    except Exception:
        # Generation failed (OOM, other runtime issue)
        logger.exception("LLM generation failed")
        return None
    return None
