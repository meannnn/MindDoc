# MindDoc FastAPI Migration Guide
## Step-by-Step Implementation Plan

**Project Goal:** Migrate MindDoc from Flask to FastAPI, transforming it into a Dify-integrated API that converts markdown teaching designs into formatted Word documents.

**Author:** MindSpring Team  
**Date:** 2025-01-22  
**Status:** Planning Phase

**📖 COMPANION DOCUMENT:** See `TEMPLATE_MAPPING.md` for detailed Word template analysis and field mappings based on your real Dify output!

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture Design](#architecture-design)
3. [Template Mapping](#template-mapping)
4. [Implementation Steps](#implementation-steps)
5. [File Structure](#file-structure)
6. [Testing Plan](#testing-plan)
7. [Deployment](#deployment)

---

## 🎯 Project Overview

### Current State (Flask)
- Flask-based web application
- Document upload and analysis
- spaCy NLP integration
- Real-time document editing

### Target State (FastAPI)
- FastAPI-based API service
- Dify workflow integration
- Markdown → Word document conversion
- Template-based document generation
- LLM agent support for content enhancement

### Key Features
1. **Dify Integration**: Accept JSON with markdown content
2. **Markdown Parser**: Extract title and sections from markdown
3. **Template Engine**: Fill Word template with parsed content
4. **LLM Middleware**: Copy from MindGraph for AI enhancements
5. **API-First**: RESTful API with OpenAPI documentation

---

## 🏗️ Architecture Design

### Technology Stack

```
┌─────────────────────────────────────────────────────────────┐
│                        MindDoc FastAPI                       │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   Dify API   │───▶│  FastAPI     │───▶│   Word Doc   │  │
│  │   (Markdown) │    │  Router      │    │  (Template)  │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│                               │                               │
│                               ▼                               │
│                      ┌────────────────┐                      │
│                      │  Markdown      │                      │
│                      │  Parser        │                      │
│                      └────────────────┘                      │
│                               │                               │
│                               ▼                               │
│                      ┌────────────────┐                      │
│                      │  LLM Agent     │                      │
│                      │  (Optional)    │                      │
│                      └────────────────┘                      │
│                               │                               │
│                               ▼                               │
│                      ┌────────────────┐                      │
│                      │  Document      │                      │
│                      │  Generator     │                      │
│                      └────────────────┘                      │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Component Breakdown

1. **FastAPI Main App** (`main.py`)
   - Application initialization
   - Middleware configuration
   - Router registration
   - Lifespan management

2. **Routers** (`routers/`)
   - `document.py`: Document generation API
   - `health.py`: Health check endpoints
   - `api.py`: Additional API endpoints

3. **Services** (`services/`)
   - `markdown_parser.py`: Parse markdown into structured data
   - `document_generator.py`: Fill Word template with data
   - `template_manager.py`: Manage Word templates

4. **Clients** (`clients/`)
   - `llm.py`: LLM client (copied from MindGraph)
   - `omni_client.py`: Omni client (copied from MindGraph)

5. **Models** (`models/`)
   - `requests.py`: Pydantic request models
   - `responses.py`: Pydantic response models

6. **Config** (`config/`)
   - `settings.py`: Configuration management

---

## 📊 Template Mapping

**⚠️ CRITICAL: Read this section before implementing!**

The Word template (`教学设计模板.docx`) has a specific structure with:
- **3 tables** for structured data
- **69 paragraphs** for narrative content
- **Specific fields** that need to be mapped from Dify output

### 📄 Detailed Mapping Document

See **`TEMPLATE_MAPPING.md`** for comprehensive documentation including:

- **Complete template structure analysis**
- **Field-by-field mapping** from Dify sections to template cells
- **Enhanced parser implementation** with regex patterns
- **Enhanced generator code** for table population
- **Real example** based on your IPv4 teaching design

### Key Mappings

| Dify Section | Template Location | Method |
|--------------|-------------------|--------|
| `# [Title]` | Table 0, Row 0 | Direct |
| `## 课例基本信息` | Table 0 (学科、年级、课时) | Regex extraction |
| `## 教学活动设计` | Table 1 (教师/学生活动) | Subsection parsing |
| `## 思维训练点` | Table 2 (认知冲突、思维图示) | Numbered list parsing |
| Other sections | Paragraphs | Direct content insertion |

### Two Approaches Available

#### 🌟 **Option A: LLM Agent Parser (RECOMMENDED)** 
See **`LLM_AGENT_PARSER.md`** for:
- Uses **Qwen-turbo** for intelligent extraction
- ✅ **Flexible:** Handles variations in formatting
- ✅ **Robust:** No brittle regex patterns
- ✅ **Smart:** Self-correcting with validation
- ⚠️ **Cost:** ~$0.0002 per document (极其便宜！)

#### Option B: Regex Parser (Fallback)
See **`TEMPLATE_MAPPING.md`** for:
- Uses regex patterns for extraction
- ✅ **Fast:** Instant processing
- ✅ **Free:** No API costs
- ❌ **Brittle:** Breaks on format changes

### Implementation Priority

1. **Phase 5.1**: Implement `LLMAgentParser` (from LLM_AGENT_PARSER.md) 🌟
2. **Phase 5.2**: Keep `MarkdownParser` as fallback (from TEMPLATE_MAPPING.md)
3. **Phase 5.3**: Implement `SmartDocumentGenerator` (from LLM_AGENT_PARSER.md)
4. **Phase 6.2**: Use LLM agent in API routes

**📖 READ `LLM_AGENT_PARSER.md` before starting Phase 5!**

---

## 📝 Implementation Steps

### Phase 1: Project Setup ✅

#### Step 1.1: Backup Current Project
```bash
# Create backup of current Flask application
cd "C:\Users\roywa\Documents\Cursor Projects\MindDoc"
git add .
git commit -m "Backup before FastAPI migration"
```

**Checklist:**
- [ ] Git commit current state
- [ ] Document current Flask routes
- [ ] List current dependencies

---

#### Step 1.2: Create New Directory Structure

**Action:** Create new FastAPI directory structure

```
MindDoc/
├── app/                      # Keep old Flask app (deprecated)
├── main.py                   # NEW: FastAPI entry point
├── config/                   # NEW: Configuration
│   ├── __init__.py
│   └── settings.py
├── clients/                  # NEW: LLM clients (from MindGraph)
│   ├── __init__.py
│   ├── llm.py
│   └── omni_client.py
├── models/                   # NEW: Pydantic models
│   ├── __init__.py
│   ├── requests.py
│   └── responses.py
├── routers/                  # NEW: API routes
│   ├── __init__.py
│   ├── document.py
│   └── health.py
├── services/                 # NEW: Business logic
│   ├── __init__.py
│   ├── markdown_parser.py
│   ├── document_generator.py
│   └── template_manager.py
├── templates/                # Word templates
│   └── 教学设计模板.docx
├── output/                   # NEW: Generated documents
├── logs/                     # Logs
├── tests/                    # NEW: Test suite
│   ├── __init__.py
│   ├── test_markdown_parser.py
│   ├── test_document_generator.py
│   └── test_api.py
├── requirements.txt          # NEW: Updated dependencies
├── .env.example              # Environment variables
├── README.md                 # Updated documentation
└── run_server.py             # NEW: Server runner script
```

**Checklist:**
- [ ] Create directory structure
- [ ] Move Word template to `templates/` folder
- [ ] Create `output/` folder for generated documents
- [ ] Create empty `__init__.py` files

---

#### Step 1.3: Update Dependencies

**Action:** Create new `requirements.txt` for FastAPI

**File:** `requirements.txt`
```txt
# FastAPI Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
pydantic-settings==2.1.0

# Document Processing
python-docx==1.1.0
python-markdown==3.5.1
markdown2==2.4.12
beautifulsoup4==4.12.3

# LLM Clients (from MindGraph)
aiohttp==3.9.1
openai==1.10.0
dashscope==1.17.0

# Utilities
python-dotenv==1.0.0
python-multipart==0.0.6

# Optional: NLP (if needed)
# spacy==3.7.2
# textstat==0.7.3
```

**Installation Command:**
```bash
pip install -r requirements.txt
```

**Checklist:**
- [ ] Create new requirements.txt
- [ ] Install dependencies in virtual environment
- [ ] Test imports

---

### Phase 2: Core Infrastructure 🔧

#### Step 2.1: Configuration Management

**Action:** Create `config/settings.py` (inspired by MindGraph)

**File:** `config/settings.py`

```python
"""
MindDoc Configuration Module
=============================
Centralized configuration for FastAPI MindDoc application.
"""

from dotenv import load_dotenv
load_dotenv()

import os
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class Config:
    """Configuration management for MindDoc"""
    
    def __init__(self):
        self._cache = {}
    
    # ============================================================================
    # SERVER CONFIGURATION
    # ============================================================================
    
    @property
    def HOST(self) -> str:
        """Server host address"""
        return os.getenv('HOST', '0.0.0.0')
    
    @property
    def PORT(self) -> int:
        """Server port"""
        return int(os.getenv('PORT', '5000'))
    
    @property
    def DEBUG(self) -> bool:
        """Debug mode"""
        return os.getenv('DEBUG', 'False').lower() == 'true'
    
    @property
    def LOG_LEVEL(self) -> str:
        """Logging level"""
        return os.getenv('LOG_LEVEL', 'INFO').upper()
    
    # ============================================================================
    # LLM CONFIGURATION (from MindGraph)
    # ============================================================================
    
    @property
    def QWEN_API_KEY(self) -> Optional[str]:
        """Qwen API key"""
        return os.getenv('QWEN_API_KEY')
    
    @property
    def QWEN_API_URL(self) -> str:
        """Qwen API URL"""
        return os.getenv('QWEN_API_URL', 
                        'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions')
    
    @property
    def QWEN_MODEL_CLASSIFICATION(self) -> str:
        """Qwen model for classification (fast)"""
        return os.getenv('QWEN_MODEL_CLASSIFICATION', 'qwen-turbo')
    
    @property
    def QWEN_MODEL_GENERATION(self) -> str:
        """Qwen model for generation (quality)"""
        return os.getenv('QWEN_MODEL_GENERATION', 'qwen-plus')
    
    @property
    def QWEN_TEMPERATURE(self) -> float:
        """LLM temperature"""
        return float(os.getenv('QWEN_TEMPERATURE', '0.7'))
    
    @property
    def QWEN_MAX_TOKENS(self) -> int:
        """Max tokens for LLM"""
        return int(os.getenv('QWEN_MAX_TOKENS', '3000'))
    
    @property
    def QWEN_TIMEOUT(self) -> int:
        """LLM timeout in seconds"""
        return int(os.getenv('QWEN_TIMEOUT', '40'))
    
    # ============================================================================
    # DOCUMENT PROCESSING CONFIGURATION
    # ============================================================================
    
    @property
    def TEMPLATE_DIR(self) -> str:
        """Word template directory"""
        return os.getenv('TEMPLATE_DIR', 'templates')
    
    @property
    def OUTPUT_DIR(self) -> str:
        """Generated document output directory"""
        return os.getenv('OUTPUT_DIR', 'output')
    
    @property
    def MAX_DOCUMENT_SIZE(self) -> int:
        """Max document size in bytes (16MB)"""
        return int(os.getenv('MAX_DOCUMENT_SIZE', '16777216'))
    
    @property
    def DEFAULT_TEMPLATE(self) -> str:
        """Default Word template filename"""
        return os.getenv('DEFAULT_TEMPLATE', '教学设计模板.docx')
    
    # ============================================================================
    # VALIDATION
    # ============================================================================
    
    def validate_config(self) -> bool:
        """Validate configuration"""
        if not self.QWEN_API_KEY:
            logger.warning("QWEN_API_KEY not set")
            return False
        return True
    
    def print_config_summary(self):
        """Print configuration summary"""
        logger.info("=" * 80)
        logger.info("MindDoc Configuration")
        logger.info("=" * 80)
        logger.info(f"Server: {self.HOST}:{self.PORT}")
        logger.info(f"Debug: {self.DEBUG}")
        logger.info(f"Log Level: {self.LOG_LEVEL}")
        logger.info(f"Template Dir: {self.TEMPLATE_DIR}")
        logger.info(f"Output Dir: {self.OUTPUT_DIR}")
        logger.info(f"LLM: {self.QWEN_MODEL_GENERATION}")
        logger.info("=" * 80)


# Global config instance
config = Config()
```

**File:** `config/__init__.py`
```python
from .settings import config

__all__ = ['config']
```

**Checklist:**
- [ ] Create `config/settings.py`
- [ ] Create `config/__init__.py`
- [ ] Test configuration loading

---

#### Step 2.2: Environment Setup

**Action:** Create `.env.example` template

**File:** `.env.example`

```bash
# Server Configuration
HOST=0.0.0.0
PORT=5000
DEBUG=False
LOG_LEVEL=INFO

# LLM Configuration (Optional - for AI enhancements)
QWEN_API_KEY=your-qwen-api-key-here
QWEN_API_URL=https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
QWEN_MODEL_CLASSIFICATION=qwen-turbo
QWEN_MODEL_GENERATION=qwen-plus
QWEN_TEMPERATURE=0.7
QWEN_MAX_TOKENS=3000
QWEN_TIMEOUT=40

# Document Processing
TEMPLATE_DIR=templates
OUTPUT_DIR=output
MAX_DOCUMENT_SIZE=16777216
DEFAULT_TEMPLATE=教学设计模板.docx
```

**Action:** Copy to `.env` and configure

```bash
cp .env.example .env
# Edit .env with your actual API keys
```

**Checklist:**
- [ ] Create `.env.example`
- [ ] Create `.env` (add to .gitignore)
- [ ] Configure API keys

---

### Phase 3: LLM Client Integration 🤖

#### Step 3.1: Copy LLM Clients from MindGraph

**Action:** Copy `clients/` folder from MindGraph

**Files to Copy:**
1. `clients/__init__.py`
2. `clients/llm.py` (QwenClient, DeepSeekClient, KimiClient, HunyuanClient)
3. `clients/omni_client.py` (Optional - for voice features)

**Command:**
```bash
# From MindDoc directory
cp -r "../MindGraph/clients" "./clients"
```

**Modifications Needed:**
- Update imports to use new `config.settings` path
- Remove any MindGraph-specific dependencies

**Checklist:**
- [ ] Copy LLM client files
- [ ] Update import paths
- [ ] Test client initialization

---

### Phase 4: Data Models 📊

#### Step 4.1: Create Pydantic Request Models

**Action:** Define API request models

**File:** `models/requests.py`

```python
"""
Request Models for MindDoc API
Pydantic models for request validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class DifyMarkdownRequest(BaseModel):
    """Request model for Dify markdown input"""
    
    answer: str = Field(
        ...,
        description="Markdown content from Dify workflow",
        example="# IPv4网络教学设计方案\n\n## 课例基本信息\n- 学科：计算机网络基础"
    )
    files: List[str] = Field(
        default_factory=list,
        description="Optional file attachments from Dify"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "# IPv4网络教学设计方案\n\n## 课例基本信息\n- 学科：计算机网络基础",
                "files": []
            }
        }


class DocumentGenerationRequest(BaseModel):
    """Request model for direct document generation"""
    
    title: str = Field(..., description="Document title")
    content: dict = Field(..., description="Structured content sections")
    template_name: Optional[str] = Field(
        None,
        description="Word template filename (uses default if not specified)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "IPv4网络教学设计方案",
                "content": {
                    "课例基本信息": "学科：计算机网络基础",
                    "教学内容分析": "IPv4是当前互联网使用最广泛的网络层协议"
                },
                "template_name": "教学设计模板.docx"
            }
        }
```

**Checklist:**
- [ ] Create `models/requests.py`
- [ ] Define DifyMarkdownRequest
- [ ] Define DocumentGenerationRequest
- [ ] Add validation rules

---

#### Step 4.2: Create Pydantic Response Models

**Action:** Define API response models

**File:** `models/responses.py`

```python
"""
Response Models for MindDoc API
Pydantic models for response serialization
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime


class DocumentResponse(BaseModel):
    """Response model for document generation"""
    
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Status message")
    document_id: Optional[str] = Field(None, description="Generated document ID")
    download_url: Optional[str] = Field(None, description="Document download URL")
    file_path: Optional[str] = Field(None, description="Server file path")
    file_size: Optional[int] = Field(None, description="File size in bytes")
    generated_at: datetime = Field(default_factory=datetime.now, description="Generation timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Document generated successfully",
                "document_id": "doc_20250122_123456",
                "download_url": "/api/download/doc_20250122_123456",
                "file_path": "output/doc_20250122_123456.docx",
                "file_size": 45632,
                "generated_at": "2025-01-22T12:34:56"
            }
        }


class ErrorResponse(BaseModel):
    """Error response model"""
    
    success: bool = Field(False, description="Always False for errors")
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": "Invalid markdown format",
                "detail": "Could not parse markdown sections",
                "timestamp": "2025-01-22T12:34:56"
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    
    status: str = Field("ok", description="Service status")
    version: str = Field(..., description="Application version")
    timestamp: datetime = Field(default_factory=datetime.now)
```

**File:** `models/__init__.py`
```python
from .requests import DifyMarkdownRequest, DocumentGenerationRequest
from .responses import DocumentResponse, ErrorResponse, HealthResponse

__all__ = [
    'DifyMarkdownRequest',
    'DocumentGenerationRequest',
    'DocumentResponse',
    'ErrorResponse',
    'HealthResponse'
]
```

**Checklist:**
- [ ] Create `models/responses.py`
- [ ] Define DocumentResponse
- [ ] Define ErrorResponse
- [ ] Define HealthResponse
- [ ] Create `models/__init__.py`

---

### Phase 5: Core Services 🛠️

#### Step 5.1: Enhanced Markdown Parser Service

**Action:** Create enhanced markdown parser with table mapping support

**⚠️ IMPORTANT:** Use the `EnhancedMarkdownParser` code from `TEMPLATE_MAPPING.md` instead of the basic version below!

**File:** `services/enhanced_markdown_parser.py`

*See `TEMPLATE_MAPPING.md` for the complete implementation with:*
- `parse_basic_info()` - Extract 学科、年级、课时 from 课例基本信息
- `parse_teaching_activities()` - Extract 教师活动/学生活动 structures  
- `parse_thinking_points()` - Extract 认知冲突、思维图示 categories

**Basic Implementation (for reference):**

**File:** `services/markdown_parser.py`

```python
"""
Markdown Parser Service
Parse Dify markdown output into structured sections
"""

import re
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class MarkdownParser:
    """Parse markdown content into structured sections"""
    
    def __init__(self):
        self.section_pattern = re.compile(r'^##\s+(.+)$', re.MULTILINE)
        self.title_pattern = re.compile(r'^#\s+(.+)$', re.MULTILINE)
    
    def parse(self, markdown: str) -> Dict[str, any]:
        """
        Parse markdown into structured data
        
        Args:
            markdown: Markdown content from Dify
            
        Returns:
            dict: Structured content with title and sections
            
        Example:
            {
                'title': 'IPv4网络教学设计方案',
                'sections': {
                    '课例基本信息': '- 学科：计算机网络基础\\n...',
                    '教学内容分析': 'IPv4是当前...',
                    ...
                }
            }
        """
        try:
            # Extract title (first # heading)
            title_match = self.title_pattern.search(markdown)
            title = title_match.group(1).strip() if title_match else "未命名文档"
            
            # Extract sections (## headings)
            sections = {}
            section_matches = list(self.section_pattern.finditer(markdown))
            
            for i, match in enumerate(section_matches):
                section_name = match.group(1).strip()
                start_pos = match.end()
                
                # Find content until next section or end
                if i < len(section_matches) - 1:
                    end_pos = section_matches[i + 1].start()
                else:
                    end_pos = len(markdown)
                
                content = markdown[start_pos:end_pos].strip()
                sections[section_name] = content
            
            result = {
                'title': title,
                'sections': sections,
                'raw_markdown': markdown
            }
            
            logger.info(f"Parsed markdown: title='{title}', sections={len(sections)}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to parse markdown: {e}")
            raise ValueError(f"Markdown parsing failed: {str(e)}")
    
    def validate_sections(self, sections: Dict[str, str], required_sections: List[str]) -> bool:
        """
        Validate that required sections are present
        
        Args:
            sections: Parsed sections
            required_sections: List of required section names
            
        Returns:
            bool: True if all required sections present
        """
        missing_sections = [s for s in required_sections if s not in sections]
        
        if missing_sections:
            logger.warning(f"Missing required sections: {missing_sections}")
            return False
        
        return True
    
    def extract_list_items(self, content: str) -> List[str]:
        """
        Extract list items from markdown content
        
        Args:
            content: Markdown content
            
        Returns:
            list: List of items
        """
        list_pattern = re.compile(r'^\s*[-*]\s+(.+)$', re.MULTILINE)
        items = list_pattern.findall(content)
        return items
    
    def clean_content(self, content: str) -> str:
        """
        Clean markdown content for Word document
        Remove markdown syntax, keep plain text
        
        Args:
            content: Markdown content
            
        Returns:
            str: Cleaned plain text
        """
        # Remove code blocks
        content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)
        
        # Remove inline code
        content = re.sub(r'`([^`]+)`', r'\1', content)
        
        # Remove bold/italic
        content = re.sub(r'\*\*([^*]+)\*\*', r'\1', content)
        content = re.sub(r'\*([^*]+)\*', r'\1', content)
        
        # Remove links but keep text
        content = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', content)
        
        # Clean up extra whitespace
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        return content.strip()


# Global parser instance
markdown_parser = MarkdownParser()
```

**Checklist:**
- [ ] Create `services/markdown_parser.py`
- [ ] Implement parse() method
- [ ] Implement section extraction
- [ ] Add content cleaning
- [ ] Add validation methods

---

#### Step 5.2: Template Manager Service

**Action:** Manage Word templates

**File:** `services/template_manager.py`

```python
"""
Template Manager Service
Manage Word document templates
"""

import os
import logging
from pathlib import Path
from typing import Optional
from docx import Document
from config.settings import config

logger = logging.getLogger(__name__)


class TemplateManager:
    """Manage Word document templates"""
    
    def __init__(self):
        self.template_dir = Path(config.TEMPLATE_DIR)
        self.default_template = config.DEFAULT_TEMPLATE
        
        # Create template directory if not exists
        self.template_dir.mkdir(exist_ok=True)
        
        logger.info(f"TemplateManager initialized: {self.template_dir}")
    
    def get_template_path(self, template_name: Optional[str] = None) -> Path:
        """
        Get full path to template file
        
        Args:
            template_name: Template filename (uses default if None)
            
        Returns:
            Path: Full path to template file
        """
        if template_name is None:
            template_name = self.default_template
        
        template_path = self.template_dir / template_name
        
        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        return template_path
    
    def load_template(self, template_name: Optional[str] = None) -> Document:
        """
        Load Word template as Document object
        
        Args:
            template_name: Template filename
            
        Returns:
            Document: python-docx Document object
        """
        template_path = self.get_template_path(template_name)
        
        try:
            doc = Document(template_path)
            logger.info(f"Loaded template: {template_path.name}")
            return doc
        except Exception as e:
            logger.error(f"Failed to load template: {e}")
            raise ValueError(f"Template loading failed: {str(e)}")
    
    def list_templates(self) -> list:
        """
        List all available templates
        
        Returns:
            list: List of template filenames
        """
        templates = [f.name for f in self.template_dir.glob('*.docx')]
        return templates
    
    def validate_template(self, template_name: str) -> bool:
        """
        Validate template file
        
        Args:
            template_name: Template filename
            
        Returns:
            bool: True if template is valid
        """
        try:
            template_path = self.get_template_path(template_name)
            
            # Try to load it
            doc = Document(template_path)
            
            # Check if it has content
            if len(doc.paragraphs) == 0:
                logger.warning(f"Template has no paragraphs: {template_name}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Template validation failed: {e}")
            return False


# Global template manager instance
template_manager = TemplateManager()
```

**Checklist:**
- [ ] Create `services/template_manager.py`
- [ ] Implement template loading
- [ ] Add template validation
- [ ] Test with 教学设计模板.docx

---

#### Step 5.3: Enhanced Document Generator Service

**Action:** Generate Word documents with table mapping

**⚠️ IMPORTANT:** Use the `EnhancedDocumentGenerator` code from `TEMPLATE_MAPPING.md`!

**File:** `services/enhanced_document_generator.py`

*See `TEMPLATE_MAPPING.md` for the complete implementation with:*
- `fill_basic_info_table()` - Populate Table 0 with 学科、年级、课时
- `fill_teaching_activities_table()` - Populate Table 1 with activities
- `fill_thinking_points_table()` - Populate Table 2 with training points
- `fill_content_sections()` - Fill narrative sections

**Basic Implementation (for reference):**

**File:** `services/document_generator.py`

```python
"""
Document Generator Service
Generate Word documents from parsed markdown data
"""

import os
import logging
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

from config.settings import config
from services.template_manager import template_manager

logger = logging.getLogger(__name__)


class DocumentGenerator:
    """Generate Word documents from structured data"""
    
    def __init__(self):
        self.output_dir = Path(config.OUTPUT_DIR)
        self.output_dir.mkdir(exist_ok=True)
        
        logger.info(f"DocumentGenerator initialized: {self.output_dir}")
    
    def generate(
        self,
        title: str,
        sections: Dict[str, str],
        template_name: Optional[str] = None
    ) -> str:
        """
        Generate Word document from structured data
        
        Args:
            title: Document title
            sections: Dictionary of section_name: content
            template_name: Optional template name
            
        Returns:
            str: Path to generated document
        """
        try:
            # Load template
            doc = template_manager.load_template(template_name)
            
            # Clear existing content (keep styles)
            for paragraph in doc.paragraphs:
                paragraph.clear()
            
            # Add title
            title_para = doc.add_heading(title, level=1)
            title_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            
            # Add sections
            for section_name, content in sections.items():
                # Section heading
                doc.add_heading(section_name, level=2)
                
                # Section content
                # Split by paragraphs
                for para_text in content.split('\n\n'):
                    if para_text.strip():
                        para = doc.add_paragraph(para_text.strip())
            
            # Generate unique filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            doc_id = f"doc_{timestamp}_{uuid.uuid4().hex[:8]}"
            output_path = self.output_dir / f"{doc_id}.docx"
            
            # Save document
            doc.save(str(output_path))
            
            logger.info(f"Document generated: {output_path.name}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Document generation failed: {e}")
            raise ValueError(f"Failed to generate document: {str(e)}")
    
    def generate_from_template_placeholders(
        self,
        data: Dict[str, str],
        template_name: Optional[str] = None
    ) -> str:
        """
        Generate document by replacing placeholders in template
        
        Placeholders format: {{placeholder_name}}
        
        Args:
            data: Dictionary of placeholder_name: value
            template_name: Optional template name
            
        Returns:
            str: Path to generated document
        """
        try:
            # Load template
            doc = template_manager.load_template(template_name)
            
            # Replace placeholders in paragraphs
            for paragraph in doc.paragraphs:
                for key, value in data.items():
                    placeholder = f"{{{{{key}}}}}"
                    if placeholder in paragraph.text:
                        paragraph.text = paragraph.text.replace(placeholder, str(value))
            
            # Replace placeholders in tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        for key, value in data.items():
                            placeholder = f"{{{{{key}}}}}"
                            if placeholder in cell.text:
                                cell.text = cell.text.replace(placeholder, str(value))
            
            # Generate unique filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            doc_id = f"doc_{timestamp}_{uuid.uuid4().hex[:8]}"
            output_path = self.output_dir / f"{doc_id}.docx"
            
            # Save document
            doc.save(str(output_path))
            
            logger.info(f"Document generated from placeholders: {output_path.name}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Placeholder document generation failed: {e}")
            raise ValueError(f"Failed to generate document: {str(e)}")
    
    def cleanup_old_documents(self, max_age_hours: int = 24):
        """
        Clean up old generated documents
        
        Args:
            max_age_hours: Delete files older than this many hours
        """
        try:
            current_time = datetime.now()
            deleted_count = 0
            
            for file_path in self.output_dir.glob('*.docx'):
                file_age = current_time - datetime.fromtimestamp(file_path.stat().st_mtime)
                
                if file_age.total_seconds() > max_age_hours * 3600:
                    file_path.unlink()
                    deleted_count += 1
            
            if deleted_count > 0:
                logger.info(f"Cleaned up {deleted_count} old documents")
                
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")


# Global document generator instance
document_generator = DocumentGenerator()
```

**File:** `services/__init__.py`
```python
from .markdown_parser import markdown_parser
from .template_manager import template_manager
from .document_generator import document_generator

__all__ = ['markdown_parser', 'template_manager', 'document_generator']
```

**Checklist:**
- [ ] Create `services/document_generator.py`
- [ ] Implement generate() method
- [ ] Add placeholder replacement support
- [ ] Add cleanup functionality
- [ ] Create `services/__init__.py`

---

### Phase 6: API Routes 🌐

#### Step 6.1: Health Check Routes

**Action:** Create health check endpoints

**File:** `routers/health.py`

```python
"""
Health Check Routes
"""

from fastapi import APIRouter
from models.responses import HealthResponse

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="ok",
        version="1.0.0"
    )


@router.get("/ping")
async def ping():
    """Simple ping endpoint"""
    return {"message": "pong"}
```

**Checklist:**
- [ ] Create `routers/health.py`
- [ ] Implement health check
- [ ] Test endpoints

---

#### Step 6.2: Document Generation Routes

**Action:** Create main document generation API

**File:** `routers/document.py`

```python
"""
Document Generation Routes
Main API for converting Dify markdown to Word documents
"""

import logging
from fastapi import APIRouter, HTTPException, File, UploadFile
from fastapi.responses import FileResponse

from models.requests import DifyMarkdownRequest, DocumentGenerationRequest
from models.responses import DocumentResponse, ErrorResponse
from services.markdown_parser import markdown_parser
from services.document_generator import document_generator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Documents"])


@router.post("/generate-document", response_model=DocumentResponse)
async def generate_document_from_dify(request: DifyMarkdownRequest):
    """
    Generate Word document from Dify markdown output
    
    This is the main endpoint for Dify integration.
    Accepts markdown content and generates a formatted Word document.
    
    Example Dify HTTP Request Node Configuration:
    ```json
    {
      "url": "http://your-server:5000/api/generate-document",
      "method": "POST",
      "headers": {
        "Content-Type": "application/json"
      },
      "body": {
        "answer": "{{markdown_output}}",
        "files": []
      }
    }
    ```
    """
    try:
        logger.info("Received document generation request from Dify")
        
        # Parse markdown
        parsed_data = markdown_parser.parse(request.answer)
        title = parsed_data['title']
        sections = parsed_data['sections']
        
        logger.info(f"Parsed markdown: title='{title}', sections={len(sections)}")
        
        # Generate document
        file_path = document_generator.generate(
            title=title,
            sections=sections
        )
        
        # Get file info
        import os
        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        
        logger.info(f"Document generated successfully: {file_name}")
        
        return DocumentResponse(
            success=True,
            message="Document generated successfully",
            document_id=file_name.replace('.docx', ''),
            download_url=f"/api/download/{file_name}",
            file_path=file_path,
            file_size=file_size
        )
        
    except Exception as e:
        logger.error(f"Document generation failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                error="Document generation failed",
                detail=str(e)
            ).dict()
        )


@router.post("/generate-document-advanced", response_model=DocumentResponse)
async def generate_document_advanced(request: DocumentGenerationRequest):
    """
    Advanced document generation with structured input
    
    Accepts pre-parsed structured data instead of markdown.
    Useful for custom integrations.
    """
    try:
        logger.info(f"Received advanced document generation request: {request.title}")
        
        # Generate document
        file_path = document_generator.generate(
            title=request.title,
            sections=request.content,
            template_name=request.template_name
        )
        
        # Get file info
        import os
        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        
        return DocumentResponse(
            success=True,
            message="Document generated successfully",
            document_id=file_name.replace('.docx', ''),
            download_url=f"/api/download/{file_name}",
            file_path=file_path,
            file_size=file_size
        )
        
    except Exception as e:
        logger.error(f"Advanced document generation failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                error="Document generation failed",
                detail=str(e)
            ).dict()
        )


@router.get("/download/{file_name}")
async def download_document(file_name: str):
    """
    Download generated document
    
    Args:
        file_name: Document filename (from document_id)
    """
    try:
        from pathlib import Path
        from config.settings import config
        
        # Validate filename (security)
        if '..' in file_name or '/' in file_name or '\\' in file_name:
            raise HTTPException(status_code=400, detail="Invalid filename")
        
        # Construct file path
        file_path = Path(config.OUTPUT_DIR) / file_name
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        # Return file
        return FileResponse(
            path=str(file_path),
            filename=file_name,
            media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File download failed: {e}")
        raise HTTPException(status_code=500, detail="Download failed")


@router.get("/templates")
async def list_templates():
    """List available Word templates"""
    try:
        from services.template_manager import template_manager
        templates = template_manager.list_templates()
        return {"templates": templates}
    except Exception as e:
        logger.error(f"Failed to list templates: {e}")
        raise HTTPException(status_code=500, detail="Failed to list templates")
```

**File:** `routers/__init__.py`
```python
from . import health, document

__all__ = ['health', 'document']
```

**Checklist:**
- [ ] Create `routers/document.py`
- [ ] Implement `/generate-document` endpoint
- [ ] Implement `/download/{file_name}` endpoint
- [ ] Add error handling
- [ ] Create `routers/__init__.py`

---

### Phase 7: FastAPI Application 🚀

#### Step 7.1: Main Application File

**Action:** Create FastAPI application entry point

**File:** `main.py`

```python
"""
MindDoc FastAPI Application
===========================
Document generation service for Dify integration

Author: MindSpring Team
Version: 1.0.0
"""

import os
import sys
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from config.settings import config

# ============================================================================
# LOGGING SETUP
# ============================================================================

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='[%(asctime)s] %(levelname)-8s | %(name)-12s | %(message)s',
    datefmt='%H:%M:%S',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('logs/app.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)

# ============================================================================
# LIFESPAN (Startup/Shutdown)
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("=" * 80)
    logger.info("MindDoc FastAPI Starting")
    logger.info("=" * 80)
    config.print_config_summary()
    
    # Initialize directories
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    os.makedirs(config.TEMPLATE_DIR, exist_ok=True)
    
    # Validate configuration
    if not config.validate_config():
        logger.warning("Configuration validation failed - some features may not work")
    
    logger.info("Application ready")
    
    yield
    
    # Shutdown
    logger.info("=" * 80)
    logger.info("MindDoc FastAPI Shutting Down")
    logger.info("=" * 80)

# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title="MindDoc API",
    description="Document generation service for Dify markdown integration",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# ============================================================================
# MIDDLEWARE
# ============================================================================

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip compression
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Request logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests"""
    logger.debug(f"Request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.debug(f"Response: {response.status_code}")
    return response

# ============================================================================
# EXCEPTION HANDLERS
# ============================================================================

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc) if config.DEBUG else None}
    )

# ============================================================================
# ROUTER REGISTRATION
# ============================================================================

from routers import health, document

app.include_router(health.router)
app.include_router(document.router)

# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "MindDoc API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }

# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting Uvicorn server...")
    logger.info(f"Server: http://{config.HOST}:{config.PORT}")
    logger.info(f"API Docs: http://{config.HOST}:{config.PORT}/docs")
    
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
        log_level="info"
    )
```

**Checklist:**
- [ ] Create `main.py`
- [ ] Configure middleware
- [ ] Register routers
- [ ] Add exception handlers
- [ ] Test application startup

---

#### Step 7.2: Server Runner Script

**Action:** Create convenient server runner

**File:** `run_server.py`

```python
"""
MindDoc Server Runner
Convenient script to start the FastAPI server
"""

import uvicorn
from config.settings import config

if __name__ == "__main__":
    print("=" * 80)
    print("MindDoc FastAPI Server")
    print("=" * 80)
    print(f"Server: http://{config.HOST}:{config.PORT}")
    print(f"API Docs: http://{config.HOST}:{config.PORT}/docs")
    print("=" * 80)
    
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
        log_level=config.LOG_LEVEL.lower()
    )
```

**Checklist:**
- [ ] Create `run_server.py`
- [ ] Make executable
- [ ] Test server startup

---

### Phase 8: Testing 🧪

#### Step 8.1: Unit Tests

**Action:** Create unit tests for core components

**File:** `tests/test_markdown_parser.py`

```python
"""
Unit tests for markdown parser
"""

import pytest
from services.markdown_parser import markdown_parser


def test_parse_markdown():
    """Test markdown parsing"""
    markdown = """# IPv4网络教学设计方案

## 课例基本信息
- 学科：计算机网络基础
- 年级：高中

## 教学内容分析
IPv4是当前互联网使用最广泛的网络层协议"""
    
    result = markdown_parser.parse(markdown)
    
    assert result['title'] == 'IPv4网络教学设计方案'
    assert '课例基本信息' in result['sections']
    assert '教学内容分析' in result['sections']


def test_clean_content():
    """Test content cleaning"""
    content = "**Bold text** and *italic* and `code` and [link](url)"
    cleaned = markdown_parser.clean_content(content)
    
    assert '**' not in cleaned
    assert '*' not in cleaned
    assert '`' not in cleaned
    assert '[' not in cleaned
```

**File:** `tests/test_document_generator.py`

```python
"""
Unit tests for document generator
"""

import pytest
from services.document_generator import document_generator


def test_generate_document():
    """Test document generation"""
    title = "测试文档"
    sections = {
        "第一章": "这是第一章的内容",
        "第二章": "这是第二章的内容"
    }
    
    file_path = document_generator.generate(title, sections)
    
    assert file_path.endswith('.docx')
    import os
    assert os.path.exists(file_path)
    
    # Cleanup
    os.remove(file_path)
```

**File:** `tests/test_api.py`

```python
"""
API integration tests
"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'


def test_generate_document():
    """Test document generation endpoint"""
    payload = {
        "answer": "# 测试文档\n\n## 第一章\n内容1\n\n## 第二章\n内容2",
        "files": []
    }
    
    response = client.post("/api/generate-document", json=payload)
    assert response.status_code == 200
    assert response.json()['success'] == True
```

**File:** `tests/__init__.py`
```python
# Empty init file for tests
```

**Checklist:**
- [ ] Create test files
- [ ] Write unit tests
- [ ] Write integration tests
- [ ] Run tests: `pytest tests/`

---

#### Step 8.2: Manual Testing

**Action:** Test with real Dify output

**Test Script:** `test_manual.py`

```python
"""
Manual testing script
Test with real Dify output example
"""

import requests
import json

# Dify output example
dify_output = {
    "answer": """# IPv4网络教学设计方案

## 课例基本信息
- 学科：计算机网络基础
- 年级：高中信息技术/中职计算机网络专业
- 课时：1课时（45分钟）
- 主题：IPv4地址结构与分类

## 教学内容分析
IPv4是当前互联网使用最广泛的网络层协议，理解IPv4地址结构是学习网络配置、子网划分等后续内容的基础。

## 学习者分析
1. 已有知识：已掌握二进制与十进制转换、基本网络概念
2. 思维特点：形象思维较强，但对抽象网络概念理解存在困难
3. 迷思概念：
   - 可能混淆IP地址与MAC地址
   - 认为IP地址分类是固定不变的

## 教学目标及重难点
1. 能准确描述IPv4地址的组成结构（32位二进制，点分十进制表示）（重点）
2. 能区分A、B、C三类地址的特征及适用范围（重点）
""",
    "files": []
}

# Test API
url = "http://localhost:5000/api/generate-document"

print("Sending request to MindDoc API...")
response = requests.post(url, json=dify_output)

if response.status_code == 200:
    result = response.json()
    print("✅ Success!")
    print(f"Document ID: {result['document_id']}")
    print(f"Download URL: {result['download_url']}")
    print(f"File size: {result['file_size']} bytes")
else:
    print(f"❌ Error: {response.status_code}")
    print(response.text)
```

**Usage:**
```bash
# Start server
python run_server.py

# In another terminal
python test_manual.py
```

**Checklist:**
- [ ] Create `test_manual.py`
- [ ] Test with Dify example
- [ ] Verify document generation
- [ ] Check download endpoint

---

### Phase 9: Documentation 📚

#### Step 9.1: Update README

**Action:** Create comprehensive README

**File:** `README.md`

```markdown
# MindDoc - FastAPI Document Generation Service

**Transform Dify markdown output into formatted Word documents**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green.svg)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)

## 🌟 Features

- **Dify Integration**: Seamless integration with Dify workflows
- **Markdown Parsing**: Extract structured sections from markdown
- **Template Engine**: Fill Word templates with parsed content
- **API-First**: RESTful API with auto-generated documentation
- **LLM Support**: Optional AI enhancements (from MindGraph)

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone <repository-url>
cd MindDoc

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings
```

### Run Server

```bash
python run_server.py
```

Server will start at: http://localhost:5000
API Documentation: http://localhost:5000/docs

## 📖 Usage

### Dify HTTP Request Node Configuration

```json
{
  "url": "http://your-server:5000/api/generate-document",
  "method": "POST",
  "headers": {
    "Content-Type": "application/json"
  },
  "body": {
    "answer": "{{markdown_output}}",
    "files": []
  }
}
```

### Python Example

```python
import requests

dify_output = {
    "answer": "# Document Title\n\n## Section 1\nContent here...",
    "files": []
}

response = requests.post(
    "http://localhost:5000/api/generate-document",
    json=dify_output
)

result = response.json()
print(f"Document generated: {result['download_url']}")
```

## 🔧 API Endpoints

- `GET /api/health` - Health check
- `POST /api/generate-document` - Generate document from Dify markdown
- `GET /api/download/{file_name}` - Download generated document
- `GET /api/templates` - List available templates

## 📁 Project Structure

```
MindDoc/
├── main.py                 # FastAPI application
├── config/                 # Configuration
├── clients/                # LLM clients
├── models/                 # Pydantic models
├── routers/                # API routes
├── services/               # Business logic
├── templates/              # Word templates
├── output/                 # Generated documents
└── tests/                  # Test suite
```

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Manual test
python test_manual.py
```

## 📝 License

MIT License

## 👥 Team

MindSpring Team
```

**Checklist:**
- [ ] Create README.md
- [ ] Add usage examples
- [ ] Document API endpoints
- [ ] Add installation instructions

---

### Phase 10: Deployment 🚀

#### Step 10.1: Production Configuration

**Action:** Create production environment setup

**File:** `.env.production`

```bash
# Production Configuration
HOST=0.0.0.0
PORT=5000
DEBUG=False
LOG_LEVEL=INFO

# Security
SECRET_KEY=change-this-in-production

# Document Processing
MAX_DOCUMENT_SIZE=16777216
OUTPUT_DIR=/var/minddoc/output
TEMPLATE_DIR=/var/minddoc/templates

# LLM (Optional)
QWEN_API_KEY=your-production-api-key
```

**Checklist:**
- [ ] Create production config
- [ ] Set environment variables
- [ ] Configure security settings

---

#### Step 10.2: Systemd Service (Linux)

**Action:** Create systemd service for auto-start

**File:** `/etc/systemd/system/minddoc.service`

```ini
[Unit]
Description=MindDoc FastAPI Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/minddoc
Environment="PATH=/opt/minddoc/venv/bin"
ExecStart=/opt/minddoc/venv/bin/python run_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

**Commands:**
```bash
# Install service
sudo cp minddoc.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable minddoc
sudo systemctl start minddoc

# Check status
sudo systemctl status minddoc
```

**Checklist:**
- [ ] Create systemd service
- [ ] Enable auto-start
- [ ] Test service restart

---

## ✅ Final Checklist

### Phase 1: Setup
- [ ] Backup current project
- [ ] Create directory structure
- [ ] Install dependencies
- [ ] Configure environment

### Phase 2: Infrastructure
- [ ] Configuration management
- [ ] Environment variables
- [ ] Logging setup

### Phase 3: LLM Integration
- [ ] Copy LLM clients from MindGraph
- [ ] Update import paths
- [ ] Test client initialization

### Phase 4: Data Models
- [ ] Request models (Pydantic)
- [ ] Response models (Pydantic)
- [ ] Model validation

### Phase 5: Services
- [ ] Markdown parser
- [ ] Template manager
- [ ] Document generator

### Phase 6: API Routes
- [ ] Health check routes
- [ ] Document generation routes
- [ ] Download endpoints

### Phase 7: Application
- [ ] Main FastAPI app
- [ ] Middleware configuration
- [ ] Server runner script

### Phase 8: Testing
- [ ] Unit tests
- [ ] Integration tests
- [ ] Manual testing with Dify

### Phase 9: Documentation
- [ ] Update README
- [ ] API documentation
- [ ] Usage examples

### Phase 10: Deployment
- [ ] Production configuration
- [ ] Service setup
- [ ] Monitoring

---

## 🎯 Next Steps

After completing this migration:

1. **Test with Real Dify Workflow**
   - Set up HTTP Request node in Dify
   - Test end-to-end integration
   - Verify document quality

2. **Add LLM Enhancements** (Optional)
   - Content validation using LLM
   - Auto-formatting suggestions
   - Quality checks

3. **Performance Optimization**
   - Add caching for templates
   - Implement rate limiting
   - Optimize document generation

4. **Security Hardening**
   - Add authentication
   - Input validation
   - Rate limiting

---

## 📞 Support

For issues or questions:
- Check `/docs` for API documentation
- Review logs in `logs/app.log`
- Contact MindSpring Team

---

**Made with ❤️ by MindSpring Team**

