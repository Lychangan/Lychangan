"""
Tax SQL Generator - Backend API Server
Provides AI-powered SQL generation with dictionary lookup, script matching, and learning memory.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import csv
import os
import re
from typing import List, Optional
from datetime import datetime
import json

app = FastAPI(title="Tax SQL Generator API", version="1.1.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, ".data")
DICTIONARY_DIR = os.path.join(DATA_DIR, "dictionary")
EXAMPLES_DIR = os.path.join(DATA_DIR, "examples")
LEARNING_DIR = os.path.join(DATA_DIR, "learning")

# ==================== Data Loading ====================

def load_dictionary():
    """Load core dictionary CSV into structured data."""
    csv_path = os.path.join(DICTIONARY_DIR, "CommonDictionary.csv")
    tables = {}
    if not os.path.exists(csv_path):
        return tables
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) < 5:
                continue
            db_name = row[0]
            table_name = row[1]
            table_comment = row[2]
            field_name = row[3]
            field_comment = row[4]
            field_type = row[6] if len(row) > 6 else row[5]
            
            key = f"{db_name}.{table_name}"
            if key not in tables:
                tables[key] = {
                    'db': db_name,
                    'table': table_name,
                    'comment': table_comment,
                    'fields': []
                }
            tables[key]['fields'].append({
                'name': field_name,
                'comment': field_comment,
                'type': field_type
            })
    return tables

def load_wide_tables():
    """Load wide table dictionary."""
    csv_path = os.path.join(DICTIONARY_DIR, "Widetable.csv")
    tables = {}
    if not os.path.exists(csv_path):
        return tables
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) < 4:
                continue
            db_name = row[0]
            table_name = row[1]
            table_comment = row[2]
            field_name = row[3]
            field_type = row[4] if len(row) > 4 else ''
            field_comment = row[5] if len(row) > 5 else ''
            
            key = f"{db_name}.{table_name}"
            if key not in tables:
                tables[key] = {
                    'db': db_name,
                    'table': table_name,
                    'comment': table_comment,
                    'fields': []
                }
            tables[key]['fields'].append({
                'name': field_name,
                'type': field_type,
                'comment': field_comment
            })
    return tables

def load_scripts():
    """Load example scripts."""
    csv_path = os.path.join(EXAMPLES_DIR, "CommonScripts.csv")
    scripts = []
    if not os.path.exists(csv_path):
        return scripts
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        content = f.read()
    # Parse markdown sections with SQL
    pattern = r'### 示例\d+：(.*?)\*\*业务含义\*\*:(.*?)\*\*数据逻辑\*\*:(.*?)```sql(.*?)```'
    matches = re.findall(pattern, content, re.DOTALL)
    for i, (name, meaning, logic, sql) in enumerate(matches):
        scripts.append({
            'id': i + 1,
            'name': name.strip(),
            'description': meaning.strip(),
            'logic': logic.strip(),
            'sql': sql.strip()
        })
    return scripts

def load_learning_memory():
    """Load learning memory."""
    memory_path = os.path.join(LEARNING_DIR, "memory.md")
    if not os.path.exists(memory_path):
        return []
    
    with open(memory_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    memories = []
    pattern = r'### (.*?)\n- \*\*场景\*\*: (.*?)\n- \*\*原内容\*\*: (.*?)\n- \*\*纠正后\*\*: (.*?)\n- \*\*原因\*\*: (.*?)\n- \*\*适用范围\*\*: (.*?)\n- \*\*状态\*\*: (.*?)(?=\n###|\Z)'
    matches = re.findall(pattern, content, re.DOTALL)
    for scene, context, original, fixed, reason, scope, status in matches:
        memories.append({
            'scene': scene.strip(),
            'context': context.strip(),
            'original': original.strip(),
            'fixed': fixed.strip(),
            'reason': reason.strip(),
            'scope': scope.strip(),
            'status': status.strip()
        })
    return memories

def load_reusable_scripts():
    """Load reusable scripts."""
    scripts_path = os.path.join(LEARNING_DIR, "reusable_scripts.md")
    if not os.path.exists(scripts_path):
        return []
    
    with open(scripts_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    scripts = []
    pattern = r'### 脚本 \[(\d+)\]\n- \*\*名称\*\*: (.*?)\n- \*\*业务需求\*\*: (.*?)\n- \*\*关键词\*\*: (.*?)\n- \*\*数据源\*\*: (.*?)\n- \*\*创建时间\*\*: (.*?)\n- \*\*使用次数\*\*: (.*?)\n- \*\*最后使用时间\*\*: (.*?)\n\n```sql\n(.*?)\n```'
    matches = re.findall(pattern, content, re.DOTALL)
    for num, name, req, keywords, sources, created, usage, last_used, sql in matches:
        scripts.append({
            'id': int(num),
            'name': name.strip(),
            'requirement': req.strip(),
            'keywords': [k.strip() for k in keywords.split(',')],
            'sources': sources.strip(),
            'created': created.strip(),
            'usage_count': int(usage.strip()),
            'last_used': last_used.strip(),
            'sql': sql.strip()
        })
    return scripts

# Global data cache
_dictionary_cache = None
_wide_tables_cache = None
_scripts_cache = None
_learning_cache = None
_reusable_cache = None

def get_dictionary():
    global _dictionary_cache
    if _dictionary_cache is None:
        _dictionary_cache = load_dictionary()
    return _dictionary_cache

def get_wide_tables():
    global _wide_tables_cache
    if _wide_tables_cache is None:
        _wide_tables_cache = load_wide_tables()
    return _wide_tables_cache

def get_scripts():
    global _scripts_cache
    if _scripts_cache is None:
        _scripts_cache = load_scripts()
    return _scripts_cache

def get_learning_memory():
    global _learning_cache
    if _learning_cache is None:
        _learning_cache = load_learning_memory()
    return _learning_cache

def get_reusable_scripts():
    global _reusable_cache
    if _reusable_cache is None:
        _reusable_cache = load_reusable_scripts()
    return _reusable_cache

# ==================== Request/Response Models ====================

class SQLRequest(BaseModel):
    requirement: str
    time_range: Optional[str] = None
    region: Optional[str] = None
    industry: Optional[str] = None
    tax_type: Optional[str] = None

class ScriptMatchRequest(BaseModel):
    requirement: str

class LearningRecordRequest(BaseModel):
    scene: str
    original: str
    fixed: str
    reason: str
    scope: str

class SaveScriptRequest(BaseModel):
    name: str
    requirement: str
    keywords: List[str]
    sources: str
    sql: str

# ==================== API Endpoints ====================

@app.get("/api/health")
def health_check():
    return {"status": "ok", "version": "1.1.0"}

@app.get("/api/stats")
def get_stats():
    """Get skill statistics."""
    dictionary = get_dictionary()
    wide_tables = get_wide_tables()
    reusable = get_reusable_scripts()
    learning = get_learning_memory()
    
    return {
        "table_count": len(dictionary) + len(wide_tables),
        "script_count": len(reusable),
        "learning_count": len(learning),
        "dictionary_tables": len(dictionary),
        "wide_tables": len(wide_tables)
    }

@app.get("/api/dictionary")
def search_dictionary(keyword: str = ""):
    """Search dictionary by keyword."""
    dictionary = get_dictionary()
    wide_tables = get_wide_tables()
    
    results = []
    
    # Search core dictionary
    for key, table in dictionary.items():
        if not keyword or keyword.lower() in key.lower() or keyword in table['comment']:
            matched_fields = []
            for f in table['fields']:
                if not keyword or keyword in f['name'].lower() or keyword in f['comment']:
                    matched_fields.append(f)
            if matched_fields:
                results.append({
                    'source': 'core',
                    'key': key,
                    'comment': table['comment'],
                    'fields': matched_fields[:50]  # Limit fields
                })
    
    # Search wide tables
    for key, table in wide_tables.items():
        if not keyword or keyword.lower() in key.lower() or keyword in table['comment']:
            matched_fields = []
            for f in table['fields']:
                if not keyword or keyword in f['name'].lower() or keyword in f['comment']:
                    matched_fields.append(f)
            if matched_fields:
                results.append({
                    'source': 'wide',
                    'key': key,
                    'comment': table['comment'],
                    'fields': matched_fields[:50]
                })
    
    return results[:20]  # Limit results

@app.get("/api/scripts")
def get_scripts_list():
    """Get all available scripts."""
    reusable = get_reusable_scripts()
    examples = get_scripts()
    
    return {
        "reusable": reusable,
        "examples": examples
    }

@app.post("/api/match-scripts")
def match_scripts(req: ScriptMatchRequest):
    """Match scripts based on requirement keywords."""
    reusable = get_reusable_scripts()
    examples = get_scripts()
    
    keywords = extract_keywords(req.requirement)
    
    matches = []
    
    # Match reusable scripts (higher priority)
    for script in reusable:
        score = calculate_match_score(keywords, script.get('keywords', []), 
                                       script.get('name', ''), script.get('requirement', ''))
        if score > 0:
            matches.append({
                'source': 'reusable',
                'id': script['id'],
                'name': script['name'],
                'description': script['requirement'],
                'match_score': score,
                'usage_count': script['usage_count'],
                'last_used': script['last_used'],
                'sql': script['sql']
            })
    
    # Match example scripts
    for script in examples:
        score = calculate_match_score(keywords, [], script.get('name', ''), script.get('description', ''))
        if score > 0:
            matches.append({
                'source': 'example',
                'id': script['id'],
                'name': script['name'],
                'description': script['description'],
                'match_score': score,
                'sql': script['sql']
            })
    
    # Sort by score
    matches.sort(key=lambda x: x['match_score'], reverse=True)
    
    return matches[:10]

@app.post("/api/generate-sql")
async def generate_sql(req: SQLRequest):
    """Generate SQL based on requirement."""
    # First, check for matching scripts
    match_req = ScriptMatchRequest(requirement=req.requirement)
    matches = match_scripts(match_req)
    
    # If high match found, return existing script
    if matches and matches[0]['match_score'] >= 80:
        best_match = matches[0]
        return {
            'status': 'match_found',
            'match': True,
            'script': best_match,
            'message': f'找到匹配的脚本：{best_match["name"]}，匹配度 {best_match["match_score"]}'
        }
    
    # Generate new SQL using AI-like template based on dictionary
    dictionary = get_dictionary()
    wide_tables = get_wide_tables()
    learning = get_learning_memory()
    
    # Analyze requirement
    analysis = analyze_requirement(req.requirement, dictionary, wide_tables)
    
    # Generate SQL based on analysis
    sql = generate_sql_from_analysis(analysis, req)
    
    # Get applicable learning corrections
    applicable_corrections = []
    for mem in learning:
        if mem.get('status') == 'active':
            for keyword in extract_keywords(req.requirement):
                if keyword in mem.get('scope', '') or keyword in mem.get('scene', ''):
                    applicable_corrections.append(mem)
                    break
    
    return {
        'status': 'generated',
        'match': False,
        'sql': sql,
        'analysis': analysis,
        'corrections': applicable_corrections,
        'tables_used': analysis.get('tables', []),
        'fields_used': analysis.get('fields', [])
    }

@app.post("/api/save-script")
def save_script(req: SaveScriptRequest):
    """Save a confirmed script to reusable scripts."""
    scripts_path = os.path.join(LEARNING_DIR, "reusable_scripts.md")
    
    # Read existing
    if os.path.exists(scripts_path):
        with open(scripts_path, 'r', encoding='utf-8') as f:
            content = f.read()
    else:
        content = "# 可复用脚本库\n\n## 脚本清单\n\n"
    
    # Get next ID
    existing = get_reusable_scripts()
    next_id = max([s['id'] for s in existing], default=0) + 1
    
    # Add new script
    new_script = f"""
### 脚本 [{next_id}]
- **名称**: {req.name}
- **业务需求**: {req.requirement}
- **关键词**: {', '.join(req.keywords)}
- **数据源**: {req.sources}
- **创建时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
- **使用次数**: 1
- **最后使用时间**: {datetime.now().strftime('%Y-%m-%d')}

```sql
{req.sql}
```

---
"""
    content += new_script
    
    # Update count
    content = content.replace(f"## 脚本总数: {len(existing)}", f"## 脚本总数: {next_id}")
    if "## 脚本总数:" not in content:
        content += f"\n## 脚本总数: {next_id}\n"
    
    with open(scripts_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    # Clear cache
    global _reusable_cache
    _reusable_cache = None
    
    return {"status": "saved", "id": next_id, "message": "脚本已保存到可复用脚本库"}

@app.get("/api/learning")
def get_learning():
    """Get learning memory records."""
    return get_learning_memory()

@app.post("/api/learning")
def add_learning(req: LearningRecordRequest):
    """Add a learning correction record."""
    memory_path = os.path.join(LEARNING_DIR, "memory.md")
    
    record = f"""
### 纠正记录 [{datetime.now().strftime('%Y-%m-%d %H:%M')}]
- **场景**: {req.scene}
- **原内容**: {req.original}
- **纠正后**: {req.fixed}
- **原因**: {req.reason}
- **适用范围**: {req.scope}
- **状态**: active
"""
    
    if os.path.exists(memory_path):
        with open(memory_path, 'r', encoding='utf-8') as f:
            content = f.read()
    else:
        content = "# 学习记忆文件\n\n## 纠正记录\n\n"
    
    content += record
    
    with open(memory_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    global _learning_cache
    _learning_cache = None
    
    return {"status": "saved", "message": "学习记录已保存"}

# ==================== Helper Functions ====================

def extract_keywords(text):
    """Extract keywords from requirement text."""
    keywords = []
    
    # Common tax-related keywords
    tax_keywords = {
        '登记': ['登记', 'dj_nsrxx'],
        '新办': ['新办', '登记'],
        '注销': ['注销', 'dj_nsrztxxb'],
        '非正常': ['非正常', '走逃'],
        '增值税': ['增值税', '101', 'zs_wsz'],
        '企业所得税': ['企业所得税', '10104'],
        '个税': ['个税', '个人所得税', '104'],
        '申报': ['申报', 'sbxx'],
        '税款': ['税款', '缴款', 'zs_jks'],
        '退税': ['退税'],
        '纳税人': ['纳税人', 'nsrxx'],
        '户数': ['户数', 'count'],
        '统计': ['统计', 'sum', 'count'],
        '行业': ['行业', 'hy_dm'],
        '地区': ['地区', 'zgswj'],
    }
    
    for keyword, related in tax_keywords.items():
        if keyword in text:
            keywords.extend(related)
    
    return list(set(keywords))

def calculate_match_score(keywords, script_keywords, script_name, script_desc):
    """Calculate match score between keywords and script."""
    score = 0
    all_text = (script_name + ' ' + script_desc + ' ' + ' '.join(script_keywords)).lower()
    
    for kw in keywords:
        if kw.lower() in all_text:
            score += 10
    
    # Name match is more important
    name_lower = script_name.lower()
    for kw in keywords:
        if kw.lower() in name_lower:
            score += 20
    
    return min(score, 100)

def analyze_requirement(requirement, dictionary, wide_tables):
    """Analyze requirement to determine tables and fields needed."""
    keywords = extract_keywords(requirement)
    
    result = {
        'type': 'unknown',
        'tables': [],
        'fields': [],
        'filters': [],
        'description': requirement
    }
    
    # Determine query type
    if any(k in requirement for k in ['登记', '新办', '注销', '非正常']):
        result['type'] = 'registration'
    elif any(k in requirement for k in ['税款', '缴纳', '入库', '增值税', '所得税', '个税']):
        result['type'] = 'tax_payment'
    elif any(k in requirement for k in ['利润', '资产', '负债', '财务']):
        result['type'] = 'financial'
    elif any(k in requirement for k in ['风险', '任务', '应对']):
        result['type'] = 'risk'
    
    # Find relevant tables
    for key, table in dictionary.items():
        for kw in keywords:
            if kw in key.lower() or kw in table['comment']:
                if key not in result['tables']:
                    result['tables'].append(key)
                break
    
    # Find relevant fields
    for table_key in result['tables']:
        table = dictionary.get(table_key, {})
        for field in table.get('fields', []):
            for kw in keywords:
                if kw in field['name'].lower() or kw in field['comment']:
                    result['fields'].append({
                        'table': table_key,
                        'name': field['name'],
                        'comment': field['comment']
                    })
                    break
    
    return result

def generate_sql_from_analysis(analysis, req):
    """Generate SQL based on analysis."""
    query_type = analysis.get('type', 'unknown')
    
    # SQL templates for different query types
    templates = {
        'registration': generate_registration_sql(analysis, req),
        'tax_payment': generate_tax_payment_sql(analysis, req),
        'financial': generate_financial_sql(analysis, req),
        'risk': generate_risk_sql(analysis, req),
    }
    
    return templates.get(query_type, generate_default_sql(analysis, req))

def generate_registration_sql(analysis, req):
    """Generate registration-related SQL."""
    requirement = req.requirement.lower()
    
    if '注销' in requirement:
        return """-- 注销户数统计
SELECT 
    a.djxh,
    '登记口径' AS ywym,
    '注销户数' AS zbm,
    '' AS dlz,
    '户' AS dldw,
    CAST(now() AS STRING) AS tjrq,
    c.lrrq AS zdysj,
    '注销日期' AS zdysjmc,
    c.YXQQ
FROM hx_dj.dj_nsrxx a 
INNER JOIN (
    SELECT b.*,
        ROW_NUMBER() OVER(PARTITION BY b.djxh ORDER BY b.lrrq DESC) rn
    FROM hx_dj.DJ_NSRZTBGXXB b  
    WHERE b.nsrzt_dm = '07'
) c ON a.djxh = c.djxh 
WHERE a.kqccsztdjbz = 'N'
    AND c.rn = 1"""
    
    elif '新办' in requirement:
        return """-- 新办户数统计
SELECT 
    a.djxh,
    '登记口径' AS ywym,
    '新办户数' AS zbm,
    '' AS dlz,
    '户' AS dldw,
    CAST(now() AS STRING) AS tjrq,
    a.djrq AS zdysj,
    '登记日期' AS zdysjmc
FROM hx_dj.dj_nsrxx a  
WHERE a.yxbz = 'Y'
    AND a.kqccsztdjbz = 'N'
    AND CAST(a.kzztdjlx_dm AS DOUBLE) >= 1110
    AND CAST(a.kzztdjlx_dm AS DOUBLE) <= 1137
    AND a.nsrzt_dm IN ('02','03','04','05','06')
    AND SUBSTR(a.djrq, 1, 10) >= SUBSTR(CAST(TRUNC(now(), 'yy') AS STRING), 1, 10)"""
    
    elif '非正常' in requirement:
        return """-- 非正常户数统计
SELECT 
    a.djxh,
    '登记口径' AS ywym,
    '非正常户数' AS zbm,
    '' AS dlz,
    '户' AS dldw,
    CAST(now() AS STRING) AS tjrq,
    c.lrrq AS zdysj,
    '转非日期' AS zdysjmc,
    c.YXQQ
FROM hx_dj.dj_nsrxx a 
INNER JOIN (
    SELECT b.*,
        ROW_NUMBER() OVER(PARTITION BY b.djxh ORDER BY b.lrrq DESC) rn
    FROM hx_dj.DJ_NSRZTBGXXB b  
    WHERE b.nsrzt_dm IN ('05', '08')
) c ON a.djxh = c.djxh 
WHERE a.kqccsztdjbz = 'N'
    AND c.rn = 1"""
    
    else:
        return """-- 登记户数统计
SELECT 
    a.djxh,
    '登记口径' AS ywym,
    '登记户数' AS zbm,
    '' AS dlz,
    '户' AS dldw,
    CAST(now() AS STRING) AS tjrq,
    a.djrq AS zdysj,
    '登记日期' AS zdysjmc
FROM hx_dj.dj_nsrxx a  
WHERE a.yxbz = 'Y'
    AND a.kqccsztdjbz = 'N'
    AND CAST(a.kzztdjlx_dm AS DOUBLE) >= 1110
    AND CAST(a.kzztdjlx_dm AS DOUBLE) <= 1137
    AND a.nsrzt_dm IN ('02','03','04','05','06')"""

def generate_tax_payment_sql(analysis, req):
    """Generate tax payment SQL."""
    requirement = req.requirement.lower()
    
    if '增值税' in requirement:
        zsxm_filter = "t.zsxm_dm = '10101'"
    elif '企业所得税' in requirement:
        zsxm_filter = "t.zsxm_dm = '10104'"
    elif '个税' in requirement or '个人所得税' in requirement:
        zsxm_filter = "t.zsxm_dm = '10105'"
    else:
        zsxm_filter = "t.zsxm_dm LIKE '101%'"
    
    return f"""-- 纳税人缴纳税款统计
WITH rkje AS (
    SELECT rk.djxh, rk.rkrq, SUM(NVL(rk.sjje, 0)) sjje FROM (
        SELECT  
            t.djxh,
            t.sjje,
            TO_DATE(b.rkrq) rkrq
        FROM hx_zs.zs_wsz t, hx_zs.zs_jks b, hx_zs.zs_yjsf s
        WHERE t.hzspuuid = b.spuuid 
            AND t.zsuuid = s.zsuuid
            AND b.zsuuid IS NULL
            AND t.skssswjg_dm = b.SKSSSWJG_DM
            AND COALESCE(t.tzlx_dm, '1') IN ('1', '2', '3', '4')
            AND {zsxm_filter}
            AND t.yskm_dm NOT IN (
                SELECT a.yskm_dm 
                FROM hx_dm_qg.dm_gy_yskm a  
                WHERE a.yskmmc RLIKE '退税' 
                AND {zsxm_filter}
            )
        
        UNION ALL
        
        SELECT 
            t.djxh,
            t.sjje,
            TO_DATE(t.rkrq) rkrq
        FROM hx_zs.zs_jks t, hx_zs.zs_yjsf s
        WHERE t.zsuuid = s.zsuuid
            AND t.zsuuid IS NOT NULL
            AND COALESCE(t.tzlx_dm, '1') IN ('1', '2', '3', '4')
            AND {zsxm_filter}
            AND t.yskm_dm NOT IN (
                SELECT a.yskm_dm 
                FROM hx_dm_qg.dm_gy_yskm a  
                WHERE a.yskmmc RLIKE '退税' 
                AND {zsxm_filter}
            )
    ) rk
    GROUP BY rk.djxh, rk.rkrq
),
thje AS (
    SELECT 
        t.djxh,
        TO_DATE(t.thrq_1) thrq_1,
        SUM(NVL(-t.SE, 0)) SE
    FROM hx_zs.zs_srths t 
    WHERE COALESCE(t.tzlx_dm, '1') IN ('1', '2', '3', '4')
        AND {zsxm_filter}
        AND t.yskm_dm NOT IN (
            SELECT a.yskm_dm 
            FROM hx_dm_qg.dm_gy_yskm a  
            WHERE a.yskmmc RLIKE '退税' 
            AND {zsxm_filter}
        )
    GROUP BY t.djxh, TO_DATE(t.thrq_1)
)
SELECT  
    jg.djxh,
    '税款入库' AS ywym,
    '纳税人缴纳税款' AS zbm,
    SUM(jg.sjje) AS dlz,
    '元' AS dldw,
    CAST(now() AS STRING) AS tjrq,
    CAST(jg.rkrq AS STRING) AS zdysj,
    '入库日期' AS zdysjmc
FROM (
    SELECT r.djxh, CAST(r.sjje AS DECIMAL(38, 6)) sjje, r.rkrq FROM rkje r
    UNION ALL
    SELECT t.djxh, t.SE, t.thrq_1 FROM thje t
) jg 
WHERE 1=1 
GROUP BY jg.djxh, jg.rkrq"""

def generate_financial_sql(analysis, req):
    """Generate financial statement SQL."""
    return """-- 财务报表查询
SELECT 
    a.nsrsbh,
    a.nsrmc,
    l.zylwsr,
    l.yyzzsr,
    l.yysr,
    l.yycb,
    l.lrze,
    l.jlr,
    z.zcz,
    z.ldzc,
    z.gdzc,
    z.fzhj
FROM hx_dj.dj_nsrxx a
LEFT JOIN lsy_dwkb.kb_cwbb_lrb l ON a.djxh = l.djxh
LEFT JOIN lsy_dwkb.kb_cwbb_zcfzb z ON a.djxh = z.djxh
WHERE a.yxbz = 'Y'
    AND a.kqccsztdjbz = 'N'"""

def generate_risk_sql(analysis, req):
    """Generate risk management SQL."""
    return """-- 风险应对任务统计
SELECT 
    r.fxdj,
    r.ydfs_mc,
    r.ydczzt_mc,
    COUNT(DISTINCT r.rwuuid) AS task_count,
    COUNT(DISTINCT r.nsrsbh) AS taxpayer_count
FROM lsy_dwkb.yts_qlrw_bzh r
WHERE r.ydczzt_dm IS NOT NULL
GROUP BY r.fxdj, r.ydfs_mc, r.ydczzt_mc
ORDER BY task_count DESC"""

def generate_default_sql(analysis, req):
    """Generate default SQL for unknown query types."""
    return """-- 通用查询模板
SELECT 
    a.djxh,
    a.nsrsbh,
    a.nsrmc,
    COUNT(DISTINCT t.zsuuid) AS tax_count,
    SUM(NVL(t.sjje, 0)) AS total_tax
FROM hx_dj.dj_nsrxx a
LEFT JOIN hx_zs.zs_wsz t ON a.djxh = t.djxh
WHERE a.yxbz = 'Y'
    AND a.kqccsztdjbz = 'N'
    AND a.nsrzt_dm IN ('02', '03', '04', '05', '06')
GROUP BY a.djxh, a.nsrsbh, a.nsrmc"""

# Mount static files
app.mount("/", StaticFiles(directory="web", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
