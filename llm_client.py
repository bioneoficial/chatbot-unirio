"""
Cliente LLM - Integração com Google Gemini API

Este módulo encapsula a comunicação com a API do Gemini,
fornecendo uma interface simples para geração de texto.
"""

import logging
import os
from typing import Optional

import requests

logger = logging.getLogger(__name__)


class GeminiClient:
    """Cliente para API do Google Gemini."""
    
    # Modelo padrão - Gemini 1.5 Flash (rápido e econômico)
    DEFAULT_MODEL = "gemini-1.5-flash"
    
    # Timeout padrão em segundos
    DEFAULT_TIMEOUT = 10
    
    # URL base da API
    BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        timeout: int = DEFAULT_TIMEOUT
    ):
        """
        Inicializa o cliente Gemini.
        
        Args:
            api_key: Chave da API do Gemini. Se None, lê de GEMINI_API_KEY.
            model: Modelo a usar (default: gemini-1.5-flash).
            timeout: Timeout em segundos para requisições.
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = model
        self.timeout = timeout
        
        if not self.api_key:
            logger.warning("⚠️ GEMINI_API_KEY não configurada - LLM desabilitado")
        else:
            logger.info(f"✅ Cliente Gemini inicializado (modelo: {self.model})")
    
    @property
    def is_configured(self) -> bool:
        """Verifica se o cliente está configurado com API key."""
        return bool(self.api_key)
    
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
            # Montar o conteúdo da requisição
            contents = []
            
            # System prompt como primeira mensagem "user" com contexto
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n---\n\n{prompt}"
            else:
                full_prompt = prompt
            
            contents.append({
                "parts": [{"text": full_prompt}]
            })
            
            # Configuração de geração
            generation_config = {
                "maxOutputTokens": max_tokens,
                "temperature": temperature,
            }
            
            # URL da API
            url = f"{self.BASE_URL}/{self.model}:generateContent?key={self.api_key}"
            
            # Payload
            payload = {
                "contents": contents,
                "generationConfig": generation_config,
                # Safety settings mais permissivos para contexto médico
                "safetySettings": [
                    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
                    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
                    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
                    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"},
                ]
            }
            
            logger.debug(f"🤖 Chamando Gemini ({self.model})...")
            
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code != 200:
                logger.error(f"❌ Erro na API Gemini: {response.status_code} - {response.text[:200]}")
                return None
            
            data = response.json()
            
            # Extrair texto da resposta
            candidates = data.get("candidates", [])
            if not candidates:
                logger.warning("⚠️ Resposta Gemini sem candidates")
                return None
            
            content = candidates[0].get("content", {})
            parts = content.get("parts", [])
            if not parts:
                logger.warning("⚠️ Resposta Gemini sem parts")
                return None
            
            texto_gerado = parts[0].get("text", "")
            
            if texto_gerado:
                logger.info(f"✅ Gemini gerou {len(texto_gerado)} caracteres")
                return texto_gerado.strip()
            
            logger.warning("⚠️ Resposta Gemini vazia")
            return None
            
        except requests.exceptions.Timeout:
            logger.error(f"❌ Timeout ao chamar Gemini ({self.timeout}s)")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro de requisição ao Gemini: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"❌ Erro inesperado ao chamar Gemini: {str(e)}", exc_info=True)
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
