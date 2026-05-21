# 核心征管系统常用数据字典

## 数据源说明
- **库名**: `lsy_hxzg` (MPP库) / `hx_dj`, `hx_zs`, `hx_fp` 等 (Hive库)
- **数据来源**: 核心征管系统

## 常用表清单

### 登记类表 (dj_)

#### 1. dj_nsrxx - 纳税人信息表
| 字段名 | 字段注释 | 字段类型_MPP |
|--------|----------|-------------|
| djxh | 登记序号 | numeric(20,0) |
| nsrsbh | 纳税人识别号 | varchar(60) |
| nsrmc | 纳税人名称 | varchar(900) |
| shxydm | 社会信用代码 | varchar(60) |
| nsrzt_dm | 纳税人状态代码 | varchar(3) |
| djrq | 登记日期 | timestamp(0) |
| djzclx_dm | 登记注册类型代码 | varchar(3) |
| hy_dm | 行业代码 | varchar(3) |
| scjydz | 生产经营地址 | varchar(900) |
| zcdz | 注册地址 | varchar(900) |
| fddbrxm | 法定代表人姓名 | varchar(450) |
| kzztdjlx_dm | 课征主体登记类型代码 | varchar(3) |
| yxbz | 有效标志 | varchar(3) |
| kqccsztdjbz | 跨区财产税主体登记标志 | varchar(3) |
| zgswj_dm | 主管税务局代码 | varchar(33) |
| zgswskfj_dm | 主管税务所(科、分局)代码 | varchar(33) |
| ssgly_dm | 税收管理员代码 | varchar(33) |

#### 2. dj_nsrztxxb - 纳税人状态变更信息表
| 字段名 | 字段注释 | 字段类型_MPP |
|--------|----------|-------------|
| djxh | 登记序号 | numeric(20,0) |
| nsrzt_dm | 纳税人状态代码 | varchar(3) |
| yxqq | 有效期起 | timestamp(0) |
| yxqz | 有效期止 | timestamp(0) |
| lrrq | 录入日期 | timestamp(0) |
| yxbz | 有效标志 | varchar(3) |

#### 3. dj_nsrztxxb - 纳税人状态变更信息表
| 字段名 | 字段注释 | 字段类型_MPP |
|--------|----------|-------------|
| nsrztbgxxuuid | 纳税人状态变更信息UUID | varchar(96) |
| djxh | 登记序号 | numeric(20,0) |
| bgqzt_dm | 变更前状态代码 | varchar(3) |
| bgzzt_dm | 变更后状态代码 | varchar(3) |
| yxqq | 有效期起 | timestamp(0) |
| yxqz | 有效期止 | timestamp(0) |
| lrrq | 录入日期 | timestamp(0) |
| yxbz | 有效标志 | varchar(3) |

#### 4. dj_bdcxmdjxx - 不动产项目登记信息
| 字段名 | 字段注释 | 字段类型_MPP |
|--------|----------|-------------|
| bdcxmuuid | 不动产项目UUID | varchar(96) |
| bdcxmbh | 不动产项目编号 | varchar(60) |
| bdcxmmc | 不动产项目名称 | varchar(450) |
| djxh | 登记序号 | numeric(20,0) |
| xmdz | 项目地址 | varchar(900) |
| xmyt_dm | 项目用途代码 | varchar(3) |
| xmztz | 项目总投资 | numeric(18,2) |
| kgrq | 开工日期 | timestamp(0) |
| yxbz | 有效标志 | varchar(3) |

### 征收类表 (zs_)

#### 1. zs_wsz - 未税款信息表
| 字段名 | 字段注释 | 字段类型_MPP |
|--------|----------|-------------|
| djxh | 登记序号 | numeric(20,0) |
| zsuuid | 征收UUID | varchar(96) |
| zsxm_dm | 征收项目代码 | varchar(6) |
| yskm_dm | 预算科目代码 | varchar(9) |
| tzlx_dm | 提解类型代码 | varchar(3) |
| sjje | 实缴金额 | numeric(18,2) |
| skssqq | 税款所属期起 | timestamp(0) |
| skssqz | 税款所属期止 | timestamp(0) |
| hzspuuid | 核销审批UUID | varchar(96) |
| yxbz | 有效标志 | varchar(3) |

#### 2. zs_jks - 缴款书信息表
| 字段名 | 字段注释 | 字段类型_MPP |
|--------|----------|-------------|
| spuuid | 审批UUID | varchar(96) |
| zsuuid | 征收UUID | varchar(96) |
| jkspbh | 缴款书批准编号 | varchar(60) |
| jkshm | 缴款书号码 | varchar(60) |
| rkrq | 入库日期 | timestamp(0) |
| rkje | 入库金额 | numeric(18,2) |
| skssswjg_dm | 税款所属税务机关代码 | varchar(33) |
| yxbz | 有效标志 | varchar(3) |

#### 3. zs_yjsf - 应征税费信息表
| 字段名 | 字段注释 | 字段类型_MPP |
|--------|----------|-------------|
| zsuuid | 征收UUID | varchar(96) |
| yzpzxh | 应征凭证序号 | numeric(20,0) |
| zsxm_dm | 征收项目代码 | varchar(6) |
| yskm_dm | 预算科目代码 | varchar(9) |
| yjje | 应征金额 | numeric(18,2) |
| skssqq | 税款所属期起 | timestamp(0) |
| skssqz | 税款所属期止 | timestamp(0) |
| yxbz | 有效标志 | varchar(3) |

#### 4. zs_srths - 收入退还书信息表
| 字段名 | 字段注释 | 字段类型_MPP |
|--------|----------|-------------|
| thuuid | 退还UUID | varchar(96) |
| zsuuid | 征收UUID | varchar(96) |
| thje | 退还金额 | numeric(18,2) |
| rkrq | 入库日期 | timestamp(0) |
| thlx_dm | 退还类型代码 | varchar(3) |
| yxbz | 有效标志 | varchar(3) |

### 代码类表 (dm_)

#### 1. dm_gy_yskm - 预算科目代码表
| 字段名 | 字段注释 | 字段类型_MPP |
|--------|----------|-------------|
| yskm_dm | 预算科目代码 | varchar(9) |
| yskmmc | 预算科目名称 | varchar(450) |
| zsxm_dm | 征收项目代码 | varchar(6) |
| yxbz | 有效标志 | varchar(3) |

## 重要业务规则

### 纳税人状态代码
- '01': 正常
- '02': 筹建期
- '03': 停业
- '04': 歇业
- '05': 非正常
- '06': 清算
- '07': 注销

### 课征主体登记类型代码
- 1110: 单位纳税人登记
- 1120: 个体经营纳税人登记
- 1130: 临时税务登记纳税人登记
- 1131: 取得临时营业执照
- 1132: 承包承租经营
- 1133: 跨地区经营的总机构
- 1134: 未取得营业执照
- 1135: 有独立生产经营权
- 1136: 境外企业
- 1137: 非居民纳税人

### 常用过滤条件模板
```sql
-- 有效纳税人
WHERE a.yxbz = 'Y'
  AND a.kqccsztdjbz = 'N'
  
-- 正常经营状态
AND a.nsrzt_dm IN ('02', '03', '04', '05', '06')

-- 登记类型范围
AND cast(a.kzztdjlx_dm as double) >= 1110
AND cast(a.kzztdjlx_dm as double) <= 1137

-- 税种过滤 (增值税)
AND t.zsxm_dm LIKE '101%'

-- 排除退税
AND t.yskm_dm NOT IN (
    SELECT a.yskm_dm 
    FROM hx_dm_qg.dm_gy_yskm a  
    WHERE a.yskmmc LIKE '%退税%'
    AND a.zsxm_dm LIKE '101%'
)
```
