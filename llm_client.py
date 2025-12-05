"""
Cliente LLM - Integração com Google Gemini API

Este módulo encapsula a comunicação com a API do Gemini,
usando a biblioteca oficial google-generativeai.
"""

import logging
import os
from typing import Optional

# Importação da biblioteca oficial do Gemini
try:
    import google.generativeai as genai
except ImportError:
    genai = None

logger = logging.getLogger(__name__)


class GeminiClient:
    """Cliente para API do Google Gemini usando biblioteca oficial."""
    
    # Modelo padrão - Gemini 2.0 Flash Lite (rápido e econômico)
    DEFAULT_MODEL = "gemini-2.0-flash-lite"
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL
    ):
        """
        Inicializa o cliente Gemini.
        
        Args:
            api_key: Chave da API do Gemini. Se None, lê de GEMINI_API_KEY.
            model: Modelo a usar (default: gemini-2.0-flash-lite).
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = model
        self._model = None
        
        if genai is None:
            logger.error("❌ google-generativeai não instalado - LLM desabilitado")
        elif not self.api_key:
            logger.warning("⚠️ GEMINI_API_KEY não configurada - LLM desabilitado")
        else:
            try:
                genai.configure(api_key=self.api_key)
                self._model = genai.GenerativeModel(self.model_name)
                logger.info(f"✅ Cliente Gemini inicializado (modelo: {self.model_name})")
            except Exception as e:
                logger.error(f"❌ Erro ao configurar Gemini: {str(e)}")
                self._model = None
    
    @property
    def is_configured(self) -> bool:
        """Verifica se o cliente está configurado e pronto."""
        return self._model is not None
    
    def gerar_texto(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 1024,
        temperature: float = 0.7
    ) -> Optional[str]:
        """
        Gera texto usando o Gemini.
        
        Args:
            prompt: Texto do prompt do usuário.
            system_prompt: Instruções de sistema (opcional).
            max_tokens: Máximo de tokens na resposta.
            temperature: Criatividade (0.0 a 1.0).
        
        Returns:
            Texto gerado ou None se falhar.
        """
        if not self.is_configured:
            logger.warning("⚠️ Gemini não configurado, retornando None")
            return None
        
        try:
            # Montar prompt completo
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n---\n\n{prompt}"
            else:
                full_prompt = prompt
            
            logger.debug(f"🤖 Chamando Gemini ({self.model_name})...")
            
            # Chamar API usando biblioteca oficial
            response = self._model.generate_content(
                full_prompt,
                generation_config={
                    "max_output_tokens": max_tokens,
                    "temperature": temperature,
                }
            )
            
            # Extrair texto da resposta
            if response and response.text:
                texto_gerado = response.text.strip()
                logger.info(f"✅ Gemini gerou {len(texto_gerado)} caracteres")
                return texto_gerado
            
            logger.warning("⚠️ Resposta Gemini vazia")
            return None
            
        except Exception as e:
            logger.error(f"❌ Erro ao chamar Gemini: {str(e)}", exc_info=True)
            return None


# Instância global (singleton) para uso em toda aplicação
_gemini_client: Optional[GeminiClient] = None


def get_gemini_client() -> GeminiClient:
    """
    Obtém instância singleton do cliente Gemini.
    
    Returns:
        Instância do GeminiClient.
    """
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient()
    return _gemini_client
