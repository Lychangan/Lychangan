"""
ETF Investment Analyst Skill Verification Script
Verifies the integrity of the installed skill package.
"""

import os
import sys


def verify_skill(target_dir):
    print("=" * 60)
    print("ETF Investment Analyst Skill - Installation Verification")
    print("=" * 60)
    print()

    required_files = {
        'SKILL.md': 'Skill 配置文件 (MD格式)',
        '.skill.yml': 'Skill 定义文件 (YAML格式)',
        'templates/analysis_template.md': '核心指令模板',
        '.data/learning/memory.md': '学习记忆文件',
        'docs/usage_guide.md': '使用指南',
        'db.py': 'SQLite数据库管理脚本',
    }

    all_ok = True
    for rel_path, description in required_files.items():
        path = os.path.join(target_dir, rel_path)
        exists = os.path.exists(path)
        size = os.path.getsize(path) if exists else 0
        status = 'PASS' if exists else 'FAIL'
        if not exists:
            all_ok = False
        print(f'[{status}] {rel_path} ({description}) - {size:,} bytes')

    print()

    template_path = os.path.join(target_dir, 'templates', 'analysis_template.md')
    if os.path.exists(template_path):
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()

        checks = [
            ('六维评分体系', '六维综合评分' in content),
            ('动态权重分配', '权重分配' in content),
            ('风险等级可视化', '风险等级判定' in content),
            ('数据源严格限定', 'Data Sources' in content),
            ('硬性过滤规则', '硬性过滤规则' in content),
            ('信号冲突处理', '信号冲突处理' in content),
            ('多ETF对比', '多ETF对比' in content),
            ('HTML报告生成', 'frontend-design' in content),
            ('分析结果存档', 'etf-analyst-data' in content),
            ('截图识别触发', '截图' in content),
            ('akshare数据源', 'akshare' in content),
            ('双重验证机制', '双重验证' in content),
            ('反幻觉约束', '反幻觉' in content),
            ('数据合理性校验', '合理性校验' in content),
        ]

        print('模板功能验证:')
        for name, result in checks:
            status = 'PASS' if result else 'FAIL'
            if not result:
                all_ok = False
            print(f'  [{status}] {name}')

    print()

    workspace_root = os.path.dirname(target_dir)
    data_dir = os.path.join(workspace_root, 'etf-analyst-data')
    if os.path.exists(data_dir):
        print(f'[PASS] etf-analyst-data/ 数据目录存在（独立于skill目录）')
        db_path = os.path.join(data_dir, 'etf_analysis.db')
        if os.path.exists(db_path):
            db_size = os.path.getsize(db_path)
            print(f'[PASS] etf_analysis.db 数据库存在 - {db_size:,} bytes')
        else:
            print(f'[INFO] etf_analysis.db 数据库尚未创建（首次分析时自动创建）')
    else:
        print(f'[INFO] etf-analyst-data/ 数据目录尚未创建（首次分析时自动创建）')
        print(f'       数据将存储在: {data_dir}')
        print(f'       该目录独立于skill目录，重装skill不会影响数据')

    print()
    if all_ok:
        print("=" * 60)
        print("验证通过！Skill 安装成功。")
        print()
        print("重要提示：分析数据存储在 etf-analyst-data/ 目录中，")
        print("         该目录独立于skill目录，重装或更新skill不会丢失数据。")
        print("=" * 60)
    else:
        print("=" * 60)
        print("验证失败！请检查缺失的文件。")
        print("=" * 60)

    return all_ok


if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    success = verify_skill(target)
    sys.exit(0 if success else 1)
