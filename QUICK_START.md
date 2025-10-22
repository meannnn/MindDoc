# MindDoc FastAPI - Quick Start Guide

## 📚 Documentation Overview

You now have **3 key documents** to guide your migration:

### 1. 📋 `MINDDOC_FASTAPI_MIGRATION_GUIDE.md` (Main Guide)
**Purpose:** Complete step-by-step migration from Flask to FastAPI

**Contents:**
- 10 phases with 27 detailed steps
- Full code examples for every file
- Checklist for tracking progress
- Testing and deployment instructions

**Start Here:** Phase 1, Step 1.1 - Backup your project

### 2. 🤖 `LLM_AGENT_PARSER.md` (LLM Agent Approach) ⭐ RECOMMENDED
**Purpose:** Use Qwen-turbo as intelligent parser (smarter than regex!)

**Contents:**
- LLM-based markdown extraction (flexible & robust)
- Complete `LLMAgentParser` implementation
- `SmartDocumentGenerator` using parsed JSON
- Testing guide with real examples
- Cost analysis (~$0.0002 per document)

**When to Read:** Before Phase 5 (Core Services)

### 3. 📊 `TEMPLATE_MAPPING.md` (Regex Fallback)
**Purpose:** Detailed mapping with regex patterns (fallback option)

**Contents:**
- Word template structure analysis (3 tables, 69 paragraphs)
- Field-by-field mapping from your real Dify output
- Regex parser implementation (brittle but fast)
- Enhanced generator code for table population
- Real example: IPv4网络教学设计方案

**When to Read:** If you want regex fallback parser

### 4. 🚀 `QUICK_START.md` (This File)
**Purpose:** Quick reference and recommended workflow

---

## 🎯 Recommended Workflow

### Step 1: Understand the Architecture (15 mins)
```bash
# Read sections:
1. MINDDOC_FASTAPI_MIGRATION_GUIDE.md - Section "Project Overview"
2. MINDDOC_FASTAPI_MIGRATION_GUIDE.md - Section "Architecture Design"
3. TEMPLATE_MAPPING.md - Section "Template Structure Analysis"
```

### Step 2: Analyze Your Template (10 mins)
```bash
# Already done! See results in TEMPLATE_MAPPING.md
# Key findings:
- Table 0: Basic info (4×4) → 学科、年级、课时
- Table 1: Teaching activities (11×2) → 教师/学生活动
- Table 2: Thinking points (10×3) → 认知冲突、思维图示
```

### Step 3: Start Implementation (Follow the Guide)
```bash
# Phase 1: Setup (30 mins)
- Backup current project
- Create new directory structure
- Install dependencies

# Phase 2: Infrastructure (20 mins)
- Configuration management
- Environment setup

# Phase 3: Copy LLM Clients (10 mins)
- Copy from MindGraph
- Update imports

# Phase 4: Data Models (20 mins)
- Pydantic request models
- Pydantic response models

# Phase 5: Core Services (60 mins) ⚠️ USE LLM_AGENT_PARSER.md CODE!
- LLM Agent Parser (智能提取) 🌟 RECOMMENDED
- Regex Parser (回退方案，可选)
- Template manager
- Smart Document Generator (使用LLM解析的JSON)

# Phase 6: API Routes (30 mins)
- Health check routes
- Document generation endpoint
- Download endpoint

# Phase 7: FastAPI App (20 mins)
- Main application
- Middleware
- Server runner

# Phase 8: Testing (30 mins)
- Unit tests
- Integration tests
- Manual test with real Dify output

# Phase 9: Documentation (15 mins)
- Update README
- API documentation

# Phase 10: Deployment (30 mins)
- Production config
- Service setup
```

**Total Estimated Time:** 4-5 hours

---

## 🔑 Critical Code Snippets

### 🌟 Use LLM Agent Parser (RECOMMENDED from LLM_AGENT_PARSER.md)

```python
# services/llm_agent_parser.py
from services.llm_agent_parser import llm_agent_parser

# 使用LLM智能解析（一步到位！）
parsed_data = await llm_agent_parser.parse(dify_answer)

# 返回完整的结构化JSON：
# {
#   "title": "IPv4网络教学设计方案",
#   "basic_info": {
#     "subject": "计算机网络基础",
#     "grade": "高中信息技术",
#     "class_hours": "1课时（45分钟）"
#   },
#   "teaching_activities": [
#     {
#       "stage_name": "环节一：情境导入",
#       "teacher_activities": ["展示场景...", ...],
#       "student_activities": ["分组讨论...", ...],
#       "intention": "通过生活化类比..."
#     }
#   ],
#   "thinking_points": [
#     {
#       "category": "认知冲突设计",
#       "points": ["统一编址vs分级编址", ...]
#     }
#   ],
#   "content_sections": {...}
# }

# 可选：验证和增强数据
parsed_data = await llm_agent_parser.validate_and_enhance(parsed_data)
```

### Use Smart Generator (from LLM_AGENT_PARSER.md)

```python
# services/smart_document_generator.py
from services.smart_document_generator import smart_document_generator

# 直接使用LLM解析的JSON生成文档
file_path = smart_document_generator.generate(parsed_data)

# 内部自动：
# 1. 填充Table 0 (基本信息)
# 2. 填充Table 1 (教学活动)
# 3. 填充Table 2 (思维训练点)
# 4. 填充内容章节
```

### API Endpoint (Complete - Simple!)

```python
# routers/document.py
from services.llm_agent_parser import llm_agent_parser
from services.smart_document_generator import smart_document_generator

@router.post("/api/generate-document")
async def generate_document_from_dify(request: DifyMarkdownRequest):
    # 使用LLM智能解析（自动提取所有结构化数据）
    parsed_data = await llm_agent_parser.parse(request.answer)
    
    # 可选：验证和增强
    parsed_data = await llm_agent_parser.validate_and_enhance(parsed_data)
    
    # 生成文档（自动填充所有表格和内容）
    file_path = smart_document_generator.generate(parsed_data)
    
    return DocumentResponse(success=True, file_path=file_path, ...)
```

### Fallback: Regex Parser (Optional)

If you want a fallback for when LLM fails:

```python
# services/markdown_parser.py (from TEMPLATE_MAPPING.md)
from services.enhanced_markdown_parser import EnhancedMarkdownParser

parser = EnhancedMarkdownParser()
parsed_data = parser.parse(dify_answer)
# Then manually extract: basic_info, activities, thinking_points...
```

---

## 🧪 Testing Your Implementation

### Test with Real Dify Output

```python
# test_real_dify.py
import requests

dify_output = {
    "answer": """# IPv4网络教学设计方案

## 课例基本信息
- 学科：计算机网络基础
- 年级：高中信息技术
- 课时：1课时（45分钟）

## 教学活动设计

### 环节一：情境导入
教师活动1：展示场景...
学生活动1：分组讨论...
活动意图：通过生活化类比...

## 思维训练点
1. 认知冲突设计：
   - 统一编址vs分级编址
""",
    "files": []
}

response = requests.post(
    "http://localhost:5000/api/generate-document",
    json=dify_output
)

print(response.json())
# Expected: {"success": true, "document_id": "...", "download_url": "..."}
```

---

## 📊 Progress Tracker

### Phase Checklist

- [ ] **Phase 1:** Project Setup ✓
- [ ] **Phase 2:** Core Infrastructure ✓
- [ ] **Phase 3:** LLM Client Integration ✓
- [ ] **Phase 4:** Data Models ✓
- [ ] **Phase 5:** Core Services ⚠️ USE ENHANCED CODE!
- [ ] **Phase 6:** API Routes ✓
- [ ] **Phase 7:** FastAPI Application ✓
- [ ] **Phase 8:** Testing ✓
- [ ] **Phase 9:** Documentation ✓
- [ ] **Phase 10:** Deployment ✓

### Critical Implementation Checklist

- [ ] Read `TEMPLATE_MAPPING.md` before Phase 5
- [ ] Implement `EnhancedMarkdownParser` with table support
- [ ] Implement `EnhancedDocumentGenerator` with table filling
- [ ] Test with real Dify output (IPv4 example)
- [ ] Verify Table 0 (basic info) population
- [ ] Verify Table 1 (activities) population
- [ ] Verify Table 2 (thinking points) population
- [ ] Test document download
- [ ] Configure Dify HTTP Request node
- [ ] End-to-end integration test

---

## 🆘 Troubleshooting

### Issue: Template not found
```bash
# Check template location
ls templates/教学设计模板.docx

# If missing, it's in the root folder
cp 教学设计模板.docx templates/
```

### Issue: Import errors
```bash
# Install dependencies
pip install -r requirements.txt

# Install python-docx specifically
pip install python-docx
```

### Issue: Parsing fails
```bash
# Check markdown structure
python -c "from services.enhanced_markdown_parser import EnhancedMarkdownParser; parser = EnhancedMarkdownParser(); print(parser.parse('# Test\n\n## Section\nContent'))"

# Debug with logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Issue: Table not populated
```python
# Check table count
from docx import Document
doc = Document('templates/教学设计模板.docx')
print(f"Tables: {len(doc.tables)}")  # Should be 3

# Check table dimensions
for i, table in enumerate(doc.tables):
    print(f"Table {i}: {len(table.rows)} rows × {len(table.columns)} cols")
```

---

## 📞 Next Steps After Implementation

1. **Test with Dify**
   - Set up HTTP Request node
   - Test end-to-end flow
   - Verify document quality

2. **Optimize**
   - Add caching for templates
   - Implement rate limiting
   - Add document cleanup scheduler

3. **Enhance**
   - Add LLM content validation (optional)
   - Add multiple template support
   - Add document preview API

4. **Deploy**
   - Configure production environment
   - Set up monitoring
   - Create systemd service

---

## 🎉 Success Criteria

Your migration is complete when:

✅ FastAPI server starts without errors  
✅ `/api/health` returns status OK  
✅ `/docs` shows OpenAPI documentation  
✅ POST `/api/generate-document` with Dify output returns success  
✅ Downloaded Word document has correct:
   - Title in Table 0
   - Basic info (学科、年级、课时) in Table 0
   - Teaching activities in Table 1  
   - Thinking points in Table 2
   - Content sections filled correctly

---

**Good Luck! 🚀**

*If you have questions, refer back to the detailed guide or mapping document.*

**Made with ❤️ by MindSpring Team**

