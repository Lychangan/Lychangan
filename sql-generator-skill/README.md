# 税务系统大数据平台 SQL 代码生成 Skill

## 概述

本 Skill 用于根据用户描述的报表需求，结合税务数据字典、宽表字典和常用脚本示例，生成复杂嵌套的 Hive SQL 查询语句，并附带详细的说明文档。

## 使用方式

用户只需用自然语言描述报表需求，例如：
- "查询2024年1月至12月某地区增值税纳税人的申报情况"
- "统计近5年注销纳税人的数量和行业分布"
- "生成某行业企业所得税税负分析报告"

Skill 将：
1. 引导式收集必要参数（时间范围、地区、行业、税种等）
2. 查找相关数据表和字段
3. 生成可执行的 Hive SQL 脚本
4. 输出 SQL 说明文档

## 文件结构

```
sql-generator-skill/
├── .skill.yml                    # Skill 配置文件
├── .data/
│   ├── dictionary/
│   │   ├── core_dictionary.md   # 核心征管数据字典
│   │   └── wide_table_dictionary.md  # 宽表数据字典
│   └── examples/
│       └── script_examples.md   # 常用脚本示例
├── templates/
│   └── sql_template.md          # SQL 输出模板
└── docs/
    └── usage_guide.md           # 使用说明
```

## 版本信息

- 版本: 1.0.0
- 创建日期: 2026-05-18
- 适配引擎: Hive SQL
