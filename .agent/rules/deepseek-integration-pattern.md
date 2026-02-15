# Rule: DeepSeek API Integration Pattern

**Purpose:** Standardize DeepSeek API usage across all projects

**Source:** Based on deepseek_chat.py production code

---

## Service Class Template

```python
import requests
import re
from Crypto.Cipher import AES
import time
from typing import Optional, Dict
import logging

class DeepSeekService:
    """
    Reusable service for DeepSeek API integration.
    
    Handles session management, authentication challenge solving,
    and query execution with retry logic.
    
    Usage:
        service = DeepSeekService()
        response = service.query("Explain quantum computing", model="DeepSeek-V3")
    """
    
    def __init__(self, api_url: str = "https://asmodeus.free.nf"):
        """
        Initialize DeepSeek service.
        
        Args:
            api_url: Base URL for DeepSeek API (default: asmodeus.free.nf)
        """
        self.api_url = api_url
        self.session = None
        self.logger = logging.getLogger(__name__)
    
    def _create_session(self) -> requests.Session:
        """
        Create authenticated session by solving cookie challenge.
        
        The API uses an AES-encrypted cookie challenge for bot protection.
        This method:
        1. Fetches initial page with challenge
        2. Extracts hex-encoded key, IV, and encrypted data
        3. Decrypts challenge using AES CBC mode
        4. Sets cookie and completes authentication
        
        Returns:
            Authenticated requests.Session object
            
        Raises:
            Exception: If challenge extraction or decryption fails
        """
        try:
            s = requests.Session()
            s.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            
            # Get initial page with challenge
            r = s.get(self.api_url, timeout=10)
            
            # Extract hex-encoded challenge components
            nums = re.findall(r'toNumbers\("([a-f0-9]+)"\)', r.text)
            
            if len(nums) < 3:
                raise Exception(
                    f"Failed to extract authentication challenge. "
                    f"Found {len(nums)} components, expected 3."
                )
            
            # Decrypt challenge
            key = bytes.fromhex(nums[0])
            iv = bytes.fromhex(nums[1])
            encrypted_data = bytes.fromhex(nums[2])
            
            cipher = AES.new(key, AES.MODE_CBC, iv)
            decrypted = cipher.decrypt(encrypted_data)
            
            # Set authentication cookie
            s.cookies.set(
                '__test',
                decrypted.hex(),
                domain='asmodeus.free.nf'
            )
            
            # Complete authentication
            s.get(f'{self.api_url}/index.php?i=1', timeout=10)
            time.sleep(0.5)  # Rate limiting courtesy
            
            self.logger.info("DeepSeek session created successfully")
            return s
            
        except Exception as e:
            self.logger.error(f"Session creation failed: {str(e)}")
            raise
    
    def query(
        self,
        prompt: str,
        model: str = "DeepSeek-V3",
        max_retries: int = 3
    ) -> Optional[str]:
        """
        Send query to DeepSeek API with automatic retry on failure.
        
        Args:
            prompt: User query text (any length, but <2000 chars recommended)
            model: Model name (default: DeepSeek-V3)
                   Options: DeepSeek-V1, V2, V2.5, V3, V3.1, V3.2,
                           R1, R1-Distill, Coder-V2, Prover-V2, VL
            max_retries: Maximum retry attempts on failure (default: 3)
        
        Returns:
            AI response text if successful, None if all retries fail
            
        Raises:
            Exception: If all retry attempts fail
        
        Example:
            >>> service = DeepSeekService()
            >>> response = service.query("What is 2+2?")
            >>> print(response)
            "2+2 equals 4."
        """
        # Create session if not exists
        if not self.session:
            self.session = self._create_session()
        
        for attempt in range(max_retries):
            try:
                # Send query
                response = self.session.post(
                    f'{self.api_url}/deepseek.php',
                    params={'i': '1'},
                    data={
                        'model': model,
                        'question': prompt
                    },
                    timeout=30
                )
                
                # Extract answer from JSON-like response
                match = re.search(r'"answer":"(.*?)"', response.text)
                
                if match:
                    answer = match.group(1)
                    self.logger.info(
                        f"Query successful (attempt {attempt + 1}/{max_retries})"
                    )
                    return answer
                
                # No answer found - recreate session and retry
                self.logger.warning(
                    f"No answer in response (attempt {attempt + 1}/{max_retries}), "
                    f"recreating session..."
                )
                self.session = self._create_session()
                
            except requests.exceptions.Timeout:
                self.logger.error(
                    f"Query timeout (attempt {attempt + 1}/{max_retries})"
                )
                if attempt == max_retries - 1:
                    raise Exception("DeepSeek API timeout after max retries")
                time.sleep(2 ** attempt)  # Exponential backoff
                
            except Exception as e:
                self.logger.error(
                    f"Query failed (attempt {attempt + 1}/{max_retries}): {str(e)}"
                )
                if attempt == max_retries - 1:
                    raise
                time.sleep(2 ** attempt)
        
        return None
```

---

## Usage Patterns

### Pattern 1: Singleton Service (Recommended)

```python
# src/services/ai_service.py
from functools import lru_cache

@lru_cache()
def get_deepseek_service() -> DeepSeekService:
    """Get singleton DeepSeek service instance."""
    return DeepSeekService()

# Usage in FastAPI
from fastapi import Depends

@app.post('/api/v1/chat')
async def chat(
    message: str,
    service: DeepSeekService = Depends(get_deepseek_service)
):
    response = service.query(message)
    return {'response': response}
```

### Pattern 2: Context Manager

```python
class DeepSeekService:
    def __enter__(self):
        self.session = self._create_session()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            self.session.close()

# Usage
with DeepSeekService() as service:
    response = service.query("What is AI?")
```

### Pattern 3: Async Wrapper (for FastAPI)

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

class AsyncDeepSeekService:
    def __init__(self):
        self.service = DeepSeekService()
        self.executor = ThreadPoolExecutor(max_workers=5)
    
    async def query(self, prompt: str, model: str = "DeepSeek-V3"):
        """Async wrapper for synchronous DeepSeek API."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self.service.query,
            prompt,
            model
        )
```

---

## Model Selection Guide

| Model | Use Case | Speed | Quality |
|-------|----------|-------|---------|
| DeepSeek-V3 | General queries, conversation | Fast | High |
| DeepSeek-R1 | Reasoning, math, logic | Slower | Highest |
| DeepSeek-Coder-V2 | Code generation, debugging | Fast | Code-specialized |
| DeepSeek-V2.5 | Balanced performance | Medium | Good |
| DeepSeek-VL | Vision + language tasks | Medium | Multimodal |

**Default recommendation: DeepSeek-V3** (best speed/quality balance)

---

## Error Handling

### Handle Common Failures

```python
from requests.exceptions import Timeout, ConnectionError

try:
    response = service.query(prompt)
    if not response:
        # Handle empty response
        logger.error("Empty response from DeepSeek")
        return "I'm having trouble processing that right now."
        
except Timeout:
    logger.error("DeepSeek API timeout")
    return "Request timed out. Please try again."
    
except ConnectionError:
    logger.error("DeepSeek API connection failed")
    return "Service temporarily unavailable."
    
except Exception as e:
    logger.error(f"Unexpected error: {str(e)}")
    return "An error occurred. Please try again later."
```

---

## Testing Strategy

### Unit Tests with Mocking

```python
from unittest.mock import Mock, patch
import pytest

@patch('src.services.deepseek_service.requests.Session')
def test_query_success(mock_session_class):
    """Test successful query execution."""
    mock_session = Mock()
    mock_response = Mock()
    mock_response.text = '{"answer":"Test response"}'
    mock_session.post.return_value = mock_response
    mock_session_class.return_value = mock_session
    
    service = DeepSeekService()
    result = service.query("Test prompt")
    
    assert result == "Test response"
    mock_session.post.assert_called_once()

@patch('src.services.deepseek_service.requests.Session')
def test_query_retry_on_failure(mock_session_class):
    """Test retry logic on failure."""
    mock_session = Mock()
    mock_session.post.side_effect = [
        Exception("Network error"),
        Exception("Network error"),
        Mock(text='{"answer":"Success"}')
    ]
    mock_session_class.return_value = mock_session
    
    service = DeepSeekService()
    result = service.query("Test")
    
    assert result == "Success"
    assert mock_session.post.call_count == 3
```

---

## Environment Configuration

```python
# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    deepseek_api_url: str = "https://asmodeus.free.nf"
    deepseek_default_model: str = "DeepSeek-V3"
    deepseek_timeout: int = 30
    deepseek_max_retries: int = 3
    
    model_config = {"env_file": ".env"}

settings = Settings()

# Usage
service = DeepSeekService(api_url=settings.deepseek_api_url)
```

---

## Security Checklist

- [ ] API URL stored in environment variable (not hardcoded)
- [ ] Timeouts configured to prevent hanging requests
- [ ] User inputs sanitized before sending to API
- [ ] Response content validated before using
- [ ] Rate limiting implemented to prevent abuse
- [ ] Errors logged without exposing sensitive data
- [ ] Session cookies not persisted to disk
