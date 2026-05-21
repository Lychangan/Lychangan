# 宽表数据字典

## 数据源说明
- **库名**: `lsy_dwkb`
- **数据来源**: 数据仓库宽表（已做好关联和清洗）

## 常用宽表清单

### 1. dw0_dj_nsrxx_gj - 纳税人信息归集表

**说明**: 纳税人基础信息归集表，包含纳税人登记、状态、行业、地址等核心字段。

**关键字段**:

| 字段名 | 字段类型 | 字段注释 |
|--------|----------|----------|
| dsjid | string | 大数据ID |
| djxh | string | 登记序号 |
| nsrsbh | string | 纳税人识别号 |
| nsrmc | string | 纳税人名称 |
| shxydm | string | 社会信用代码 |
| nsrzt_dm | string | 纳税人状态代码 |
| nsrztlx_dm | string | 纳税人主体类型代码 |
| djrq | string | 登记日期 |
| djzclx_dm | string | 登记注册类型代码 |
| kzztdjlx_dm | string | 课征主体登记类型代码 |
| hy_dm | string | 行业代码 |
| zcdz | string | 注册地址 |
| scjydz | string | 生产经营地址 |
| fddbrxm | string | 法定代表人姓名 |
| yxbz | string | 有效标志 |
| kqccsztdjbz | string | 跨区财产税主体登记标志 |
| zgswj_dm | string | 主管税务局代码 |
| zgswskfj_dm | string | 主管税务所(科、分局)代码 |
| ssgly_dm | string | 税收管理员代码 |
| cyrs | double | 从业人数 |
| zczb | double | 注册资本 |
| tzze | double | 投资总额 |

### 2. dw0_dj_nsrxx_mx - 纳税人信息明细表

**说明**: 纳税人信息明细表，包含归集表的所有字段，并增加了名称字段（如纳税人状态名称、行业名称等）。

**新增关键字段**:

| 字段名 | 字段类型 | 字段注释 |
|--------|----------|----------|
| nsrzt_mc | string | 纳税人状态名称 |
| kzztdjlx_mc | string | 课征主体登记类型名称 |
| djzclx_mc | string | 登记注册类型名称 |
| hy_ml_mc_zy | string | 主营行业门类名称 |
| hy_dl_mc_zy | string | 主营行业大类名称 |
| hy_mc_zy | string | 主营行业名称 |
| zgswj_mc | string | 主管税务局名称 |
| ssgly_mc | string | 税收管理员名称 |

### 3. yts_qlrw_bzh - 风险应对任务明细表

**说明**: 风险管理全量任务明细表，包含风险任务分配、应对、反馈等全流程信息。

**关键字段**:

| 字段名 | 字段类型 | 字段注释 |
|--------|----------|----------|
| nsrsbh | string | 纳税人识别号 |
| nsrmc | string | 纳税人名称 |
| djxh | string | 登记序号 |
| fxxx_uuid | string | 风险信息UUID |
| rwuuid | string | 任务UUID |
| fxdj | string | 风险等级名称 |
| ydfs_dm | string | 应对方式代码 |
| ydfs_mc | string | 应对方式名称 |
| ydczzt_dm | string | 应对处置状态代码 |
| ydczzt_mc | string | 应对处置状态名称 |
| hyml_dm | string | 行业门类代码 |
| hyml | string | 行业门类 |
| hydl_dm | string | 行业大类代码 |
| hydl | string | 行业大类 |
| djzclx_dm | string | 登记注册类型代码 |
| djzclxmc | string | 登记注册类型名称 |
| cjsj | string | 创建时间 |
| fpsj | string | 分配时间 |
| bjsj | string | 办结时间 |

### 4. kb_cwbb_lrb - 利润表

**说明**: 企业财务报表利润表数据。

**关键字段**:

| 字段名 | 字段类型 | 字段注释 |
|--------|----------|----------|
| djxh | string | 登记序号 |
| ssqq | string | 所属期起 |
| ssqz | string | 所属期止 |
| zylwsr | double | 主营营业收入 |
| yyzsr | double | 营业总收入 |
| yysr | double | 营业收入 |
| yycb | double | 营业成本 |
| yyzcb | double | 营业总成本 |
| lrze | double | 利润总额 |
| jlr | double | 净利润 |

### 5. kb_cwbb_zcfzb - 资产负债表

**说明**: 企业财务报表资产负债表数据。

**关键字段**:

| 字段名 | 字段类型 | 字段注释 |
|--------|----------|----------|
| djxh | string | 登记序号 |
| ssqq | string | 所属期起 |
| ssqz | string | 所属期止 |
| zcz | double | 资产总计 |
| ldzc | double | 流动资产 |
| gdzc | double | 固定资产 |
| fzhqyqyzb | double | 负债和所有者权益总计 |
| fzhj | double | 负债合计 |
| ldhz | double | 流动负债合计 |

## 使用建议

1. **优先使用宽表**: 宽表已经做好了表关联和数据清洗，查询性能更好
2. **使用名称字段**: 明细表（_mx）包含名称字段，可以直接展示业务含义
3. **注意数据同步**: 宽表数据有同步延迟，需要最新数据时请使用核心表
