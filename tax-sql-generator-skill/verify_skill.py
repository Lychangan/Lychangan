"""
Skill Installer Verification Script
Verifies the integrity of the installed skill package.
"""

import os
import sys


def verify_skill(target_dir):
    """Verify the skill installation."""
    print("=" * 60)
    print("Tax SQL Generator Skill - Installation Verification")
    print("=" * 60)
    print()
    
    required_files = {
        'SKILL.md': 'Skill 配置文件 (MD格式)',
        'templates/sql_template.md': '核心指令模板',
        '.data/dictionary/CommonDictionary.csv': '核心征管数据字典',
        '.data/dictionary/Widetable.csv': '宽表数据字典',
        '.data/examples/CommonScripts.csv': '常用脚本示例',
        '.data/examples/script_examples.md': '脚本示例文档',
        '.data/learning/memory.md': '学习记忆文件',
        '.data/learning/reusable_scripts.md': '可复用脚本库',
        'docs/usage_guide.md': '使用指南',
        'README.md': '项目说明',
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
    
    # Verify template content
    template_path = os.path.join(target_dir, 'templates', 'sql_template.md')
    if os.path.exists(template_path):
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        checks = [
            ('字典查询指令', '规则1' in content),
            ('脚本匹配推荐', '规则4' in content),
            ('学习记忆机制', '规则6' in content),
            ('生成后确认', '规则8' in content),
            ('可复用脚本库', 'reusable_scripts.md' in content),
            ('匹配优先级', '可复用脚本库 > 常用脚本示例' in content),
        ]
        
        print('模板功能验证:')
        for name, result in checks:
            status = 'PASS' if result else 'FAIL'
            if not result:
                all_ok = False
            print(f'  [{status}] {name}')
    
    print()
    if all_ok:
        print("=" * 60)
        print("验证通过！Skill 安装成功。")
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
