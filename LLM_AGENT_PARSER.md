# LLM Agent-Based Parser
## Using Qwen 3 Turbo for Intelligent Markdown Extraction

**Date:** 2025-01-22  
**Approach:** Replace rigid regex patterns with flexible LLM-based extraction  
**Model:** Qwen-turbo (fast & cheap classification/extraction)

---

## 🎯 Why LLM Agent Parser?

### Problems with Regex/Keyword Approach ❌
- **Brittle:** Breaks if section names change (e.g., "课例基本信息" → "基本信息")
- **Rigid:** Cannot handle variations in formatting
- **Complex:** Requires many regex patterns for different structures
- **Error-prone:** Fails on edge cases

### Benefits of LLM Agent ✅
- **Flexible:** Understands context, not just keywords
- **Robust:** Handles variations in section names and formats
- **Intelligent:** Can extract data even from unstructured content
- **Simple:** One prompt replaces dozens of regex patterns
- **Self-documenting:** Prompt describes what to extract

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Dify Markdown Input                       │
│              (任意格式的教学设计文档)                          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              LLM Agent Parser (Qwen-turbo)                   │
│  Prompt: "Extract teaching design fields as JSON..."         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   Structured JSON Output                     │
│  {                                                           │
│    "title": "IPv4网络教学设计方案",                           │
│    "basic_info": {...},                                      │
│    "teaching_activities": [...],                             │
│    "thinking_points": [...]                                  │
│  }                                                           │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              Enhanced Document Generator                     │
│         (直接使用JSON填充Word模板)                            │
└─────────────────────────────────────────────────────────────┘
```

---

## 📝 LLM Agent Parser Implementation

### File: `services/llm_agent_parser.py`

```python
"""
LLM Agent-Based Markdown Parser
使用Qwen 3 turbo智能提取教学设计文档字段
"""

import json
import logging
from typing import Dict, List, Optional
from clients.llm import qwen_client_classification

logger = logging.getLogger(__name__)


class LLMAgentParser:
    """使用LLM智能解析教学设计markdown"""
    
    def __init__(self):
        self.llm_client = qwen_client_classification  # Fast & cheap model
        self.extraction_prompt = self._build_extraction_prompt()
    
    def _build_extraction_prompt(self) -> str:
        """构建提取prompt"""
        return """你是一个专业的教学设计文档解析助手。

任务：从给定的教学设计markdown文档中提取结构化信息，输出为JSON格式。

要求：
1. 提取文档标题（通常是第一个一级标题）
2. 提取基本信息（学科、年级、课时、主题等）
3. 提取教学活动（环节名称、教师活动、学生活动、活动意图）
4. 提取思维训练点（类别和具体训练点）
5. 提取其他重要章节内容

输出格式（严格JSON）：
{
  "title": "文档标题",
  "basic_info": {
    "subject": "学科名称",
    "grade": "年级",
    "class_hours": "课时",
    "topic": "主题",
    "textbook": "教材版本（如果有）",
    "teacher": "教师姓名（如果有）",
    "school": "学校（如果有）"
  },
  "content_sections": {
    "教学内容分析": "内容...",
    "学习者分析": "内容...",
    "教学目标及重难点": "内容...",
    "教学评价": "内容...",
    "总结": "内容..."
  },
  "teaching_activities": [
    {
      "stage_name": "环节一：情境导入",
      "teacher_activities": [
        "展示两个场景：场景A...",
        "提问：\"这两种情况...\""
      ],
      "student_activities": [
        "分组讨论并回答...",
        "提出\"小区编号可以简单连续\"等观点"
      ],
      "intention": "通过生活化类比引发对地址分配方式的思考..."
    }
  ],
  "thinking_points": [
    {
      "category": "认知冲突设计",
      "points": [
        "统一编址vs分级编址的需求矛盾",
        "有限地址空间与快速增长的网络规模"
      ]
    },
    {
      "category": "思维图示运用",
      "points": [
        "三层结构图（具体→抽象）",
        "四象限比较表",
        "决策树工具"
      ]
    }
  ]
}

注意事项：
- 如果某个字段在文档中不存在，设为null或空字符串
- 保持原文内容，不要添加或修改
- 活动描述要完整，保留关键信息
- 严格输出JSON格式，不要有额外的文字说明
"""
    
    async def parse(self, markdown: str) -> Dict:
        """
        使用LLM智能解析markdown
        
        Args:
            markdown: Dify输出的markdown内容
            
        Returns:
            dict: 结构化的JSON数据
        """
        try:
            logger.info("Starting LLM-based markdown parsing...")
            
            # 构建messages
            messages = [
                {"role": "system", "content": self.extraction_prompt},
                {"role": "user", "content": f"请解析以下教学设计文档：\n\n{markdown}"}
            ]
            
            # 调用LLM
            response = await self.llm_client.chat_completion(
                messages=messages,
                temperature=0.1,  # 低温度，保证稳定输出
                max_tokens=3000
            )
            
            logger.debug(f"LLM response: {response[:200]}...")
            
            # 解析JSON
            # 尝试提取JSON（可能被markdown代码块包裹）
            json_str = self._extract_json_from_response(response)
            parsed_data = json.loads(json_str)
            
            logger.info("LLM parsing successful")
            return parsed_data
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            logger.error(f"Response was: {response}")
            # 回退到基础解析
            return self._fallback_parse(markdown)
        
        except Exception as e:
            logger.error(f"LLM parsing failed: {e}")
            # 回退到基础解析
            return self._fallback_parse(markdown)
    
    def _extract_json_from_response(self, response: str) -> str:
        """从LLM响应中提取JSON（可能被markdown代码块包裹）"""
        import re
        
        # 尝试提取```json ... ```代码块
        json_match = re.search(r'```json\s*([\s\S]*?)\s*```', response)
        if json_match:
            return json_match.group(1).strip()
        
        # 尝试提取``` ... ```代码块
        code_match = re.search(r'```\s*([\s\S]*?)\s*```', response)
        if code_match:
            return code_match.group(1).strip()
        
        # 尝试找到JSON对象（以{开头，}结尾）
        json_obj_match = re.search(r'\{[\s\S]*\}', response)
        if json_obj_match:
            return json_obj_match.group(0)
        
        # 直接返回原始响应
        return response.strip()
    
    def _fallback_parse(self, markdown: str) -> Dict:
        """回退方案：基础解析"""
        logger.warning("Using fallback parser (basic extraction)")
        
        # 简单的回退方案
        import re
        
        # 提取标题
        title_match = re.search(r'^#\s+(.+)$', markdown, re.MULTILINE)
        title = title_match.group(1) if title_match else "未命名文档"
        
        # 提取章节
        sections = {}
        section_pattern = r'^##\s+(.+?)$'
        section_matches = list(re.finditer(section_pattern, markdown, re.MULTILINE))
        
        for i, match in enumerate(section_matches):
            section_name = match.group(1).strip()
            start_pos = match.end()
            
            if i < len(section_matches) - 1:
                end_pos = section_matches[i + 1].start()
            else:
                end_pos = len(markdown)
            
            content = markdown[start_pos:end_pos].strip()
            sections[section_name] = content
        
        return {
            "title": title,
            "basic_info": {},
            "content_sections": sections,
            "teaching_activities": [],
            "thinking_points": []
        }
    
    async def validate_and_enhance(self, parsed_data: Dict) -> Dict:
        """
        使用LLM验证和增强提取的数据
        
        Args:
            parsed_data: 初次解析的数据
            
        Returns:
            dict: 验证和增强后的数据
        """
        try:
            validation_prompt = """你是数据验证助手。检查以下教学设计数据是否完整和正确。

要求：
1. 检查必填字段是否存在（title, basic_info.subject, basic_info.grade）
2. 验证数据格式是否正确
3. 如果发现缺失或错误，尝试从content_sections中补全
4. 输出修正后的完整JSON

返回格式：
{
  "is_valid": true/false,
  "issues": ["问题1", "问题2"],
  "corrected_data": {...完整的JSON数据...}
}
"""
            
            messages = [
                {"role": "system", "content": validation_prompt},
                {"role": "user", "content": f"请验证数据：\n\n{json.dumps(parsed_data, ensure_ascii=False, indent=2)}"}
            ]
            
            response = await self.llm_client.chat_completion(
                messages=messages,
                temperature=0.1,
                max_tokens=3000
            )
            
            json_str = self._extract_json_from_response(response)
            validation_result = json.loads(json_str)
            
            if validation_result.get("is_valid"):
                logger.info("Data validation passed")
                return validation_result.get("corrected_data", parsed_data)
            else:
                issues = validation_result.get("issues", [])
                logger.warning(f"Validation issues: {issues}")
                return validation_result.get("corrected_data", parsed_data)
                
        except Exception as e:
            logger.error(f"Validation failed: {e}")
            return parsed_data  # Return original on error


# Global instance
llm_agent_parser = LLMAgentParser()
```

---

## 🔄 Updated Document Generator

### File: `services/smart_document_generator.py`

```python
"""
Smart Document Generator
使用LLM解析的结构化数据生成Word文档
"""

import logging
from typing import Dict, List
from datetime import datetime
import uuid
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

from config.settings import config
from services.template_manager import template_manager

logger = logging.getLogger(__name__)


class SmartDocumentGenerator:
    """基于LLM解析数据的智能文档生成器"""
    
    def __init__(self):
        self.output_dir = Path(config.OUTPUT_DIR)
        self.output_dir.mkdir(exist_ok=True)
    
    def generate(
        self,
        parsed_data: Dict,
        template_name: str = None
    ) -> str:
        """
        从LLM解析的数据生成Word文档
        
        Args:
            parsed_data: LLM解析的结构化数据
            template_name: 模板名称
            
        Returns:
            str: 生成的文档路径
        """
        try:
            # 加载模板
            doc = template_manager.load_template(template_name)
            
            # 填充表格0：基本信息
            self._fill_basic_info_table(doc, parsed_data)
            
            # 填充表格1：教学活动
            self._fill_teaching_activities_table(doc, parsed_data)
            
            # 填充表格2：思维训练点
            self._fill_thinking_points_table(doc, parsed_data)
            
            # 填充内容章节
            self._fill_content_sections(doc, parsed_data)
            
            # 生成文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            doc_id = f"doc_{timestamp}_{uuid.uuid4().hex[:8]}"
            output_path = self.output_dir / f"{doc_id}.docx"
            
            # 保存
            doc.save(str(output_path))
            
            logger.info(f"Document generated: {output_path.name}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Document generation failed: {e}")
            raise ValueError(f"Failed to generate document: {str(e)}")
    
    def _fill_basic_info_table(self, doc: Document, data: Dict):
        """填充基本信息表（表格0）"""
        if len(doc.tables) < 1:
            logger.warning("No Table 0 found")
            return
        
        table = doc.tables[0]
        title = data.get('title', '教学设计')
        basic_info = data.get('basic_info', {})
        
        # 标题（第一行）
        if len(table.rows) > 0:
            table.rows[0].cells[0].text = f"《{title}》教学设计"
        
        # 基本信息（后续行）
        if len(table.rows) > 1:
            # 学科年级行
            if basic_info.get('grade'):
                table.rows[1].cells[1].text = basic_info['grade']
            if basic_info.get('subject'):
                table.rows[1].cells[3].text = basic_info['subject']
        
        if len(table.rows) > 2:
            # 教材课时行
            if basic_info.get('textbook'):
                table.rows[2].cells[1].text = basic_info['textbook']
            if basic_info.get('class_hours'):
                table.rows[2].cells[3].text = basic_info['class_hours']
        
        if len(table.rows) > 3:
            # 教师单位行
            if basic_info.get('school'):
                table.rows[3].cells[1].text = basic_info['school']
            if basic_info.get('teacher'):
                table.rows[3].cells[3].text = basic_info['teacher']
    
    def _fill_teaching_activities_table(self, doc: Document, data: Dict):
        """填充教学活动表（表格1）"""
        if len(doc.tables) < 2:
            logger.warning("No Table 1 found")
            return
        
        table = doc.tables[1]
        activities = data.get('teaching_activities', [])
        
        if not activities:
            logger.info("No teaching activities to fill")
            return
        
        # 清除现有行（保留表头）
        while len(table.rows) > 1:
            table._element.remove(table.rows[-1]._element)
        
        # 添加活动
        for activity in activities:
            # 环节标题行
            row = table.add_row()
            stage_name = activity.get('stage_name', '未命名环节')
            row.cells[0].text = stage_name
            row.cells[1].text = stage_name
            
            # 教师/学生活动行
            teacher_acts = activity.get('teacher_activities', [])
            student_acts = activity.get('student_activities', [])
            
            max_acts = max(len(teacher_acts), len(student_acts))
            
            for i in range(max_acts):
                row = table.add_row()
                
                if i < len(teacher_acts):
                    row.cells[0].text = f"教师活动{i+1}：\n{teacher_acts[i]}"
                
                if i < len(student_acts):
                    row.cells[1].text = f"学生活动{i+1}：\n{student_acts[i]}"
            
            # 活动意图行
            intention = activity.get('intention', '')
            if intention:
                row = table.add_row()
                row.cells[0].text = f"活动意图：\n{intention}"
                row.cells[1].text = f"活动意图：\n{intention}"
    
    def _fill_thinking_points_table(self, doc: Document, data: Dict):
        """填充思维训练点表（表格2）"""
        if len(doc.tables) < 3:
            logger.warning("No Table 2 found")
            return
        
        table = doc.tables[2]
        thinking_points = data.get('thinking_points', [])
        
        if not thinking_points:
            logger.info("No thinking points to fill")
            return
        
        # 清除现有行（保留表头）
        while len(table.rows) > 1:
            table._element.remove(table.rows[-1]._element)
        
        # 添加训练点
        for point_group in thinking_points:
            category = point_group.get('category', '未分类')
            points = point_group.get('points', [])
            
            for i, point in enumerate(points):
                row = table.add_row()
                row.cells[0].text = category
                row.cells[1].text = f"{category}{i+1}："
                row.cells[2].text = point
    
    def _fill_content_sections(self, doc: Document, data: Dict):
        """填充内容章节到段落"""
        content_sections = data.get('content_sections', {})
        
        if not content_sections:
            logger.info("No content sections to fill")
            return
        
        # 查找合适的位置插入内容
        # 这里简化处理：在文档末尾添加
        for section_name, content in content_sections.items():
            # 添加章节标题
            heading = doc.add_heading(section_name, level=2)
            
            # 添加内容
            paragraphs = content.split('\n\n')
            for para_text in paragraphs:
                if para_text.strip():
                    doc.add_paragraph(para_text.strip())


# Global instance
smart_document_generator = SmartDocumentGenerator()
```

---

## 🌐 Updated API Route

### File: `routers/document.py` (Updated)

```python
"""
Document Generation Routes with LLM Agent Parser
"""

import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from models.requests import DifyMarkdownRequest
from models.responses import DocumentResponse, ErrorResponse
from services.llm_agent_parser import llm_agent_parser
from services.smart_document_generator import smart_document_generator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Documents"])


@router.post("/generate-document", response_model=DocumentResponse)
async def generate_document_from_dify(request: DifyMarkdownRequest):
    """
    使用LLM智能解析Dify markdown，生成Word文档
    
    优势：
    - 无需精确匹配章节名称
    - 自动处理格式变化
    - 智能提取结构化数据
    - 更鲁棒和灵活
    """
    try:
        logger.info("Received document generation request")
        
        # 使用LLM智能解析
        parsed_data = await llm_agent_parser.parse(request.answer)
        
        logger.info(f"Parsed data: title='{parsed_data.get('title')}', "
                   f"activities={len(parsed_data.get('teaching_activities', []))}, "
                   f"thinking_points={len(parsed_data.get('thinking_points', []))}")
        
        # 可选：验证和增强数据
        parsed_data = await llm_agent_parser.validate_and_enhance(parsed_data)
        
        # 生成文档
        file_path = smart_document_generator.generate(parsed_data)
        
        # 返回结果
        import os
        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        
        logger.info(f"Document generated: {file_name}")
        
        return DocumentResponse(
            success=True,
            message="Document generated successfully using LLM agent",
            document_id=file_name.replace('.docx', ''),
            download_url=f"/api/download/{file_name}",
            file_path=file_path,
            file_size=file_size
        )
        
    except Exception as e:
        logger.error(f"Document generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                error="Document generation failed",
                detail=str(e)
            ).dict()
        )
```

---

## 🧪 Testing the LLM Agent Parser

### File: `test_llm_parser.py`

```python
"""
Test LLM Agent Parser
"""

import asyncio
from services.llm_agent_parser import llm_agent_parser

# Real Dify output
dify_markdown = """# IPv4网络教学设计方案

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

## 教学活动设计

### 环节一：情境导入（认知冲突创设）
教师活动1：展示两个场景：
- 场景A：某小区有500户居民，每户分配一个独立门牌号
- 场景B：某大学有20000名学生，需要为每台学生电脑编号
提问："这两种情况下的编号系统设计思路应该有何不同？"

学生活动1：分组讨论并回答，可能提出"小区编号可以简单连续""大学编号需要分区段"等观点

活动意图：通过生活化类比引发对地址分配方式的思考，为IP地址分类做铺垫，制造"统一编号vs分级编号"的认知冲突。

### 环节二：概念建构（思维可视化）
教师活动2：
1. 用思维图示展示IP地址的"三层蛋糕"结构
2. 引导学生用"四象限法"分析不同类别地址

学生活动2：
1. 练习二进制与点分十进制的转换
2. 在提供的IP地址列表中用不同颜色标注网络位和主机位
3. 完成四象限分析表

活动意图：通过多层思维图示将抽象概念具体化，四象限工具帮助学生系统比较不同地址类别的特征。

## 思维训练点
1. 认知冲突设计：
   - 统一编址vs分级编址的需求矛盾
   - 有限地址空间与快速增长的网络规模
2. 思维图示运用：
   - 三层结构图（具体→抽象）
   - 四象限比较表
   - 决策树工具
3. 变式设计：
   - 不同规模组织的地址需求案例
   - 从分类编址到无类别的思维拓展

## 总结
传统IP地址教学往往陷入二进制转换的机械训练，学生难以理解设计原理和实际应用。本设计通过生活化类比建立认知桥梁，运用多维思维工具使抽象概念可视化，在真实案例变式中培养系统思维。
"""

async def test_parse():
    print("=" * 80)
    print("Testing LLM Agent Parser")
    print("=" * 80)
    
    # Parse
    result = await llm_agent_parser.parse(dify_markdown)
    
    # Display results
    import json
    print("\n📊 Parsed Result:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    # Check key fields
    print("\n✅ Validation:")
    print(f"  Title: {result.get('title')}")
    print(f"  Subject: {result.get('basic_info', {}).get('subject')}")
    print(f"  Grade: {result.get('basic_info', {}).get('grade')}")
    print(f"  Activities: {len(result.get('teaching_activities', []))}")
    print(f"  Thinking Points: {len(result.get('thinking_points', []))}")


if __name__ == "__main__":
    asyncio.run(test_parse())
```

**Run test:**
```bash
python test_llm_parser.py
```

---

## ⚖️ Comparison: Regex vs LLM Agent

| Aspect | Regex Parser | LLM Agent Parser |
|--------|--------------|------------------|
| **Flexibility** | ❌ Rigid patterns | ✅ Understands context |
| **Robustness** | ❌ Breaks on variations | ✅ Handles variations |
| **Maintenance** | ❌ Complex regex patterns | ✅ Simple prompt updates |
| **Speed** | ✅ Instant (~1ms) | ⚠️ Moderate (~2-3s) |
| **Cost** | ✅ Free | ⚠️ API calls (~$0.0001/call) |
| **Accuracy** | ⚠️ Depends on format | ✅ High with validation |
| **Error Handling** | ❌ Hard to debug | ✅ Self-correcting |

**Recommendation:** Use **LLM Agent Parser** as primary, keep regex as fallback!

---

## 🚀 Implementation Steps

1. **Copy LLM clients** from MindGraph (already planned in Phase 3)
2. **Create `llm_agent_parser.py`** with extraction prompt
3. **Create `smart_document_generator.py`** using parsed JSON
4. **Update API route** to use LLM parser
5. **Add fallback** to regex parser if LLM fails
6. **Test** with real Dify output

---

## 💰 Cost Estimation

Using **Qwen-turbo** (¥0.3/million input tokens, ¥0.6/million output tokens):

- **Input:** ~2000 tokens (teaching design markdown)
- **Output:** ~1500 tokens (structured JSON)
- **Cost per request:** ~¥0.0012 (~$0.00017)

**For 1000 documents:** ~¥1.2 (~$0.17) - 极其便宜！

---

## 📋 Updated Migration Guide

Add to **Phase 5.1**:

**Option A: LLM Agent Parser (RECOMMENDED)**
- File: `services/llm_agent_parser.py`
- Uses: Qwen-turbo for intelligent extraction
- Benefits: Flexible, robust, self-correcting

**Option B: Regex Parser (Fallback)**
- File: `services/markdown_parser.py`  
- Uses: Pattern matching
- Benefits: Fast, free, predictable

---

**Conclusion:** LLM Agent approach is **much smarter** and **more maintainable**! 🎉

