# Word Template Mapping Document
## Dify Output → Word Template Mapping

**Date:** 2025-01-22  
**Template:** 教学设计模板.docx  
**Source:** Real Dify workflow output

---

## 📋 Template Structure Analysis

### Document Statistics
- **Total Paragraphs:** 69
- **Total Tables:** 3
- **Total Sections:** 1

### Table Structure

#### Table 0: 基本信息表 (4×4)
```
[0,0]: 《XXX》或《XXX》教学设计
[1,0]: 学科年级    [1,1]: 如小学/初中/高中，一年级    [1,2]: 学科    [1,3]: 语文
[2,0]: 教材版本    [2,1]: 人教版    [2,2]: 课时说明    [2,3]: 共1课时
[3,0]: 教师单位    [3,1]: ***学校    [3,2]: 教师姓名    [3,3]: ***
```

#### Table 1: 教学活动设计 (11×2)
```
[0,0]: 教师行为    [0,1]: 学生行为
[1,0]: 环节一：xxx    [1,1]: 环节一：xxx
[2,0]: 教师活动1    [2,1]: 学生活动1
...
```

#### Table 2: 思维训练点 (10×3)
```
[0,0]: 思维训练要素    [0,1]: 思维训练点    [0,2]: 说明（100字以内）
[1,0]: 认知冲突    [1,1]: 认知冲突1：
...
```

---

## 🔄 Dify Output Structure

Based on the real Dify output example:

```json
{
  "answer": "# [TITLE]\n\n## [SECTION_1]\n[Content 1]...\n\n## [SECTION_2]\n...",
  "files": []
}
```

### Actual Sections from Example:

1. **# IPv4网络教学设计方案** (Title)
2. **## 课例基本信息** (Basic Information)
   - 学科：计算机网络基础
   - 年级：高中信息技术/中职计算机网络专业
   - 课时：1课时（45分钟）
   - 主题：IPv4地址结构与分类

3. **## 教学内容分析** (Content Analysis)
4. **## 学习者分析** (Learner Analysis)
5. **## 教学目标及重难点** (Objectives & Key Points)
6. **## 教学活动设计** (Teaching Activities)
   - ### 环节一：情境导入（认知冲突创设）
   - ### 环节二：概念建构（思维可视化）
   - ### 环节三：变式训练（思维迁移）
7. **## 教学评价** (Assessment)
8. **## 思维训练点** (Thinking Training Points)
9. **## 总结** (Summary)

---

## 🎯 Mapping Strategy

### Strategy 1: Section-Based Mapping
Map Dify sections directly to template paragraphs

### Strategy 2: Table Cell Mapping
Extract structured data from Dify sections and map to table cells

### Strategy 3: Hybrid Approach (RECOMMENDED)
- Use **Table 0** for basic information (parsed from 课例基本信息)
- Use **Paragraphs** for narrative sections
- Use **Table 1** for teaching activities (parsed from 教学活动设计)
- Use **Table 2** for thinking training points (parsed from 思维训练点)

---

## 📊 Detailed Field Mapping

### Table 0: Basic Information Mapping

| Template Cell | Source | Extraction Method |
|--------------|--------|-------------------|
| [0,0] Document Title | `# [Title]` | First H1 heading |
| [1,1] Grade Level | `## 课例基本信息` → `年级：...` | Regex: `年级[：:]\s*(.+)` |
| [1,3] Subject | `## 课例基本信息` → `学科：...` | Regex: `学科[：:]\s*(.+)` |
| [2,1] Textbook Version | `## 课例基本信息` → `教材：...` (Optional) | Regex: `教材[：:]\s*(.+)` |
| [2,3] Class Hours | `## 课例基本信息` → `课时：...` | Regex: `课时[：:]\s*(.+)` |
| [3,1] School | User input (not in Dify) | Manual entry or config |
| [3,3] Teacher Name | User input (not in Dify) | Manual entry or config |

### Content Sections Mapping

| Template Section | Dify Section | Processing |
|-----------------|--------------|------------|
| 【摘要】 | `## 总结` | Direct mapping |
| 【教学内容分析】 | `## 教学内容分析` | Direct mapping |
| 【学习者分析】 | `## 学习者分析` | Direct mapping |
| 【学习目标及重难点】 | `## 教学目标及重难点` | Direct mapping |
| 【课程结构】 | Generate from activities | Extract activity titles |
| 【学习活动】 | `## 教学活动设计` | Map to Table 1 |
| 【思维思维训练点】 | `## 思维训练点` | Map to Table 2 |

### Table 1: Teaching Activities Mapping

Parse `## 教学活动设计` subsections:

```
环节一：情境导入（认知冲突创设）
├── 教师活动1：[content]
└── 学生活动1：[content]
```

Mapping:
- Row 1: 环节名称
- Row 2+: 教师活动 → Column 0, 学生活动 → Column 1

### Table 2: Thinking Training Points Mapping

Parse `## 思维训练点` numbered list:

```
1. 认知冲突设计：
   - 统一编址vs分级编址的需求矛盾
   - 有限地址空间与快速增长的网络规模
2. 思维图示运用：
   - 三层结构图（具体→抽象）
   - 四象限比较表
   - 决策树工具
3. 变式设计：
   - 不同规模组织的地址需求案例
```

Mapping:
- Extract top-level categories: 认知冲突、思维图示、变式设计
- Map sub-items to table rows

---

## 🛠️ Implementation Code

### Enhanced Markdown Parser

```python
import re
from typing import Dict, List, Optional

class EnhancedMarkdownParser:
    """Parse Dify markdown with table mapping support"""
    
    def parse_basic_info(self, content: str) -> Dict[str, str]:
        """
        Extract basic information from 课例基本信息 section
        
        Returns:
            {
                'subject': '计算机网络基础',
                'grade': '高中信息技术',
                'class_hours': '1课时（45分钟）',
                'topic': 'IPv4地址结构与分类'
            }
        """
        info = {}
        
        # Extract subject
        subject_match = re.search(r'学科[：:]\s*([^\n]+)', content)
        if subject_match:
            info['subject'] = subject_match.group(1).strip()
        
        # Extract grade
        grade_match = re.search(r'年级[：:]\s*([^\n]+)', content)
        if grade_match:
            info['grade'] = grade_match.group(1).strip()
        
        # Extract class hours
        hours_match = re.search(r'课时[：:]\s*([^\n]+)', content)
        if hours_match:
            info['class_hours'] = hours_match.group(1).strip()
        
        # Extract topic
        topic_match = re.search(r'主题[：:]\s*([^\n]+)', content)
        if topic_match:
            info['topic'] = topic_match.group(1).strip()
        
        return info
    
    def parse_teaching_activities(self, content: str) -> List[Dict[str, str]]:
        """
        Parse teaching activities into structured format
        
        Returns:
            [
                {
                    'stage_name': '环节一：情境导入',
                    'teacher_activities': ['教师活动1：...', ...],
                    'student_activities': ['学生活动1：...', ...],
                    'intention': '活动意图：...'
                },
                ...
            ]
        """
        activities = []
        
        # Find all stage sections (###)
        stage_pattern = r'###\s+(.+?)(?=###|##|$)'
        stages = re.finditer(stage_pattern, content, re.DOTALL)
        
        for stage_match in stages:
            stage_name = stage_match.group(1).split('\n')[0].strip()
            stage_content = stage_match.group(1)
            
            activity = {
                'stage_name': stage_name,
                'teacher_activities': [],
                'student_activities': [],
                'intention': ''
            }
            
            # Extract teacher activities
            teacher_pattern = r'教师活动\d+[：:](.*?)(?=学生活动|活动意图|###|$)'
            teacher_matches = re.finditer(teacher_pattern, stage_content, re.DOTALL)
            for match in teacher_matches:
                activity['teacher_activities'].append(match.group(1).strip())
            
            # Extract student activities
            student_pattern = r'学生活动\d+[：:](.*?)(?=教师活动|活动意图|###|$)'
            student_matches = re.finditer(student_pattern, stage_content, re.DOTALL)
            for match in student_matches:
                activity['student_activities'].append(match.group(1).strip())
            
            # Extract intention
            intention_match = re.search(r'活动意图[：:](.*?)(?=###|##|$)', stage_content, re.DOTALL)
            if intention_match:
                activity['intention'] = intention_match.group(1).strip()
            
            activities.append(activity)
        
        return activities
    
    def parse_thinking_points(self, content: str) -> List[Dict[str, str]]:
        """
        Parse thinking training points
        
        Returns:
            [
                {
                    'category': '认知冲突设计',
                    'points': ['统一编址vs分级编址的需求矛盾', ...]
                },
                ...
            ]
        """
        thinking_points = []
        
        # Find numbered sections
        section_pattern = r'\d+\.\s+(.+?)[：:](.*?)(?=\d+\.|##|$)'
        sections = re.finditer(section_pattern, content, re.DOTALL)
        
        for section_match in sections:
            category = section_match.group(1).strip()
            points_text = section_match.group(2).strip()
            
            # Extract bullet points
            points = []
            bullet_pattern = r'[-•]\s+(.+?)(?=\n|$)'
            for point_match in re.finditer(bullet_pattern, points_text):
                points.append(point_match.group(1).strip())
            
            thinking_points.append({
                'category': category,
                'points': points
            })
        
        return thinking_points
```

### Enhanced Document Generator

```python
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

class EnhancedDocumentGenerator:
    """Generate Word document with table mapping"""
    
    def fill_basic_info_table(self, doc: Document, title: str, info: Dict[str, str]):
        """Fill Table 0 with basic information"""
        table = doc.tables[0]
        
        # Title
        table.rows[0].cells[0].text = title
        
        # Grade Level
        if 'grade' in info:
            table.rows[1].cells[1].text = info['grade']
        
        # Subject
        if 'subject' in info:
            table.rows[1].cells[3].text = info['subject']
        
        # Textbook (optional)
        if 'textbook' in info:
            table.rows[2].cells[1].text = info['textbook']
        
        # Class Hours
        if 'class_hours' in info:
            table.rows[2].cells[3].text = info['class_hours']
    
    def fill_teaching_activities_table(self, doc: Document, activities: List[Dict[str, str]]):
        """Fill Table 1 with teaching activities"""
        table = doc.tables[1]
        
        # Clear existing rows (keep header)
        while len(table.rows) > 1:
            table._element.remove(table.rows[-1]._element)
        
        for activity in activities:
            # Add stage row
            row = table.add_row()
            row.cells[0].text = activity['stage_name']
            row.cells[1].text = activity['stage_name']
            
            # Add teacher/student activity rows
            max_activities = max(
                len(activity['teacher_activities']),
                len(activity['student_activities'])
            )
            
            for i in range(max_activities):
                row = table.add_row()
                
                if i < len(activity['teacher_activities']):
                    row.cells[0].text = f"教师活动{i+1}：\n{activity['teacher_activities'][i]}"
                
                if i < len(activity['student_activities']):
                    row.cells[1].text = f"学生活动{i+1}：\n{activity['student_activities'][i]}"
            
            # Add intention row
            if activity['intention']:
                row = table.add_row()
                row.cells[0].text = f"活动意图：\n{activity['intention']}"
                row.cells[1].text = f"活动意图：\n{activity['intention']}"
    
    def fill_thinking_points_table(self, doc: Document, thinking_points: List[Dict[str, str]]):
        """Fill Table 2 with thinking training points"""
        table = doc.tables[2]
        
        # Clear existing rows (keep header)
        while len(table.rows) > 1:
            table._element.remove(table.rows[-1]._element)
        
        for point_group in thinking_points:
            category = point_group['category']
            points = point_group['points']
            
            for i, point in enumerate(points):
                row = table.add_row()
                row.cells[0].text = category
                row.cells[1].text = f"{category}{i+1}："
                row.cells[2].text = point
```

---

## 📝 Usage Example

```python
from services.enhanced_markdown_parser import EnhancedMarkdownParser
from services.enhanced_document_generator import EnhancedDocumentGenerator
from docx import Document

# Parse Dify output
parser = EnhancedMarkdownParser()
parsed_data = parser.parse(dify_answer)

# Extract structured data
basic_info = parser.parse_basic_info(parsed_data['sections']['课例基本信息'])
activities = parser.parse_teaching_activities(parsed_data['sections']['教学活动设计'])
thinking_points = parser.parse_thinking_points(parsed_data['sections']['思维训练点'])

# Load template
doc = Document('templates/教学设计模板.docx')

# Generate document
generator = EnhancedDocumentGenerator()
generator.fill_basic_info_table(doc, parsed_data['title'], basic_info)
generator.fill_teaching_activities_table(doc, activities)
generator.fill_thinking_points_table(doc, thinking_points)

# Fill other sections
generator.fill_content_sections(doc, parsed_data['sections'])

# Save
doc.save('output/generated_document.docx')
```

---

## ✅ Validation Checklist

- [ ] Title extraction from `# [Title]`
- [ ] Basic info parsing (学科、年级、课时、主题)
- [ ] Table 0 population
- [ ] Teaching activities parsing (环节、教师活动、学生活动)
- [ ] Table 1 population
- [ ] Thinking points parsing
- [ ] Table 2 population
- [ ] Content sections filling
- [ ] Document formatting preserved

---

## 🔧 Configuration

Add to `config/settings.py`:

```python
@property
def REQUIRE_BASIC_INFO_FIELDS(self) -> List[str]:
    """Required fields in 课例基本信息"""
    return ['学科', '年级', '课时']

@property
def DEFAULT_SCHOOL(self) -> str:
    """Default school name if not provided"""
    return os.getenv('DEFAULT_SCHOOL', '***学校')

@property
def DEFAULT_TEACHER(self) -> str:
    """Default teacher name if not provided"""
    return os.getenv('DEFAULT_TEACHER', '***')
```

---

## 📞 Next Steps

1. **Implement Enhanced Parser** - Create `services/enhanced_markdown_parser.py`
2. **Implement Enhanced Generator** - Create `services/enhanced_document_generator.py`
3. **Update API Route** - Use enhanced services in `routers/document.py`
4. **Add Tests** - Test with real Dify output
5. **Document API** - Update OpenAPI docs with examples

---

**Document Version:** 1.0  
**Last Updated:** 2025-01-22  
**Author:** MindSpring Team

