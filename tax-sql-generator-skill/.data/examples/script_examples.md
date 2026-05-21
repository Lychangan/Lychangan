# 常用脚本示例

## 说明
以下为税务系统常用报表的可执行SQL脚本示例，可用于参考和复用。

## 示例1：登记户数统计

**业务含义**: 统计截至某一时点，已办理税务登记的有效纳税人（排除跨区财产税主体）

**数据逻辑**:
- 取纳税人登记表 DJ_NSRXX
- 登记日期 <= 统计截止时点
- 有效标志为Y
- 跨区财产税主体标志为N
- 课征主体登记类型范围: 1110-1137
- 纳税人状态: '02','03','04','05','06'

```sql
select 
    a.djxh
    ,'登记口径' ywym
    ,'登记户数' zbm
    ,'' dlz
    ,'户' dldw
    ,cast(now() as string) tjrq
    ,a.djrq as zdysj
    ,'登记日期' zdysjmc
from hx_dj.dj_nsrxx a  
where a.yxbz = 'Y'
    and a.kqccsztdjbz = 'N'
    and cast(a.kzztdjlx_dm as double) >= 1110
    and cast(a.kzztdjlx_dm as double) <= 1137
    and a.nsrzt_dm in ('02','03','04','05','06')
```

## 示例2：新办户数统计

**业务含义**: 统计统计时间范围内新办税务登记的纳税人

**数据逻辑**:
- 与登记户数类似，增加登记日期在统计时间范围内

```sql
select 
    a.djxh
    ,'登记口径' ywym
    ,'新办户数' zbm
    ,'' dlz
    ,'户' dldw
    ,cast(now() as string) tjrq
    ,a.djrq as zdysj
    ,'登记日期' zdysjmc
from hx_dj.dj_nsrxx a  
where a.yxbz = 'Y'
    and a.kqccsztdjbz = 'N'
    and cast(a.kzztdjlx_dm as double) >= 1110
    and cast(a.kzztdjlx_dm as double) <= 1137
    and a.nsrzt_dm in ('02','03','04','05','06')
    and substr(a.djrq, 1, 10) >= substr(cast(trunc(now(), 'yy') as string), 1, 10)
```

## 示例3：注销户数统计

**业务含义**: 统计统计时间范围内办理注销的纳税人

**数据逻辑**:
- 使用纳税人状态变更信息表 DJ_NSRZTBGXXB
- 状态变更为 '07'（注销）
- 使用 row_number() 取最新变更记录

```sql
select 
    a.djxh
    ,'登记口径' ywym
    ,'注销户数' zbm
    ,'' dlz
    ,'户' dldw
    ,cast(now() as string) tjrq
    ,c.lrrq as zdysj
    ,'注销日期' zdysjmc
    ,c.YXQQ
from hx_dj.dj_nsrxx a 
inner join (
    select b.*
    ,row_number() over(partition by b.djxh order by b.lrrq desc) rn
    from hx_dj.DJ_NSRZTBGXXB b  
    where b.nsrzt_dm = '07'
    and to_date(b.YXQQ) >= to_date(years_add(now(), -5))
    and to_date(b.YXQZ) <= to_date(now())
) c on a.djxh = c.djxh 
where a.kqccsztdjbz = 'N'
    and c.rn = 1
```

## 示例4：非正常户数统计

**业务含义**: 统计转为非正常户的纳税人

**数据逻辑**:
- 状态变更为 '05'（非正常）或 '08'（走逃失联）

```sql
select 
    a.djxh
    ,'登记口径' ywym
    ,'非正常户数' zbm
    ,'' dlz
    ,'户' dldw
    ,cast(now() as string) tjrq
    ,c.lrrq as zdysj
    ,'转非日期' zdysjmc
    ,c.YXQQ
from hx_dj.dj_nsrxx a 
inner join (
    select b.*
    ,row_number() over(partition by b.djxh order by b.lrrq desc) rn
    from hx_dj.DJ_NSRZTBGXXB b  
    where b.nsrzt_dm in ('05', '08')
    and to_date(b.YXQQ) >= to_date(years_add(now(), -5))
    and to_date(b.YXQZ) <= to_date(now())
) c on a.djxh = c.djxh 
where a.kqccsztdjbz = 'N'
    and c.rn = 1
```

## 示例5：纳税人缴纳税款统计

**业务含义**: 统计统计期间内缴纳的各项税款总额，扣除退税

**数据逻辑**:
- 入库金额：从缴款书表和未税款表关联获取
- 退还金额：从收入退还书表获取
- 最终金额 = 入库金额 - 退还金额

```sql
with rkje as (
    select rk.djxh, rk.rkrq, sum(nvl(rk.sjje, 0)) sjje from (
        select  
            t.djxh,
            t.sjje,
            to_date(b.rkrq) rkrq
        from hx_zs.zs_wsz t, hx_zs.zs_jks b, hx_zs.zs_yjsf s
        where t.hzspuuid = b.spuuid 
            and t.zsuuid = s.zsuuid
            and b.zsuuid is null
            and t.skssswjg_dm = b.SKSSSWJG_DM
            and coalesce(t.tzlx_dm, '1') in ('1', '2', '3', '4')
            and t.zsxm_dm like '101%'
            and t.yskm_dm not in (
                select a.yskm_dm 
                from hx_dm_qg.dm_gy_yskm a  
                where a.yskmmc rlike '退税' 
                and a.zsxm_dm like '101%'
            )
            and to_date(b.rkrq) >= to_date(years_add(now(), -5))
            and to_date(b.rkrq) <= to_date(now())
        
        union all
        
        select 
            t.djxh,
            t.sjje,
            to_date(t.rkrq) rkrq
        from hx_zs.zs_jks t, hx_zs.zs_yjsf s
        where t.zsuuid = s.zsuuid
            and t.zsuuid is not null
            and coalesce(t.tzlx_dm, '1') in ('1', '2', '3', '4')
            and t.zsxm_dm like '101%'
            and t.yskm_dm not in (
                select a.yskm_dm 
                from hx_dm_qg.dm_gy_yskm a  
                where a.yskmmc rlike '退税' 
                and a.zsxm_dm like '101%'
            )
            and to_date(t.rkrq) >= to_date(years_add(now(), -5))
            and to_date(t.rkrq) <= to_date(now())
    ) rk
    group by rk.djxh, rk.rkrq
),
thje as (
    select 
        t.djxh,
        to_date(t.thrq_1) thrq_1,
        sum(nvl(-t.SE, 0)) SE
    from hx_zs.zs_srths t 
    where coalesce(t.tzlx_dm, '1') in ('1', '2', '3', '4')
        and t.zsxm_dm like '101%'
        and t.yskm_dm not in (
            select a.yskm_dm 
            from hx_dm_qg.dm_gy_yskm a  
            where a.yskmmc rlike '退税' 
            and a.zsxm_dm like '101%'
        )
        and to_date(t.thrq_1) >= to_date(years_add(now(), -5))
        and to_date(t.thrq_1) <= to_date(now())
    group by t.djxh, to_date(t.thrq_1)
)
select  
    jg.djxh,
    '税款入库' ywym,
    '纳税人缴纳税款' zbm,
    sum(jg.sjje) dlz,
    '元' dldw,
    cast(now() as string) tjrq,
    cast(jg.rkrq as string) zdysj,
    '入库日期' zdysjmc
from (
    select r.djxh, cast(r.sjje as decimal(38, 6)) sjje, r.rkrq from rkje r
    union all
    select t.djxh, t.SE, t.thrq_1 from thje t
) jg 
where 1=1 
group by jg.djxh, jg.rkrq
```

## 示例6：纳税人缴纳增值税统计

**业务逻辑**: 与示例5类似，仅征收项目代码改为 '10101'（增值税）

```sql
-- 关键过滤条件
t.zsxm_dm = '10101'
```

## 示例7：纳税人缴纳企业所得税统计

**业务逻辑**: 征收项目代码改为 '10104'（企业所得税）

```sql
-- 关键过滤条件
t.zsxm_dm = '10104'
```

## 通用模式总结

### 1. 登记类查询模式
```sql
from hx_dj.dj_nsrxx a  
where a.yxbz = 'Y'
    and a.kqccsztdjbz = 'N'
    and cast(a.kzztdjlx_dm as double) between 1110 and 1137
    and a.nsrzt_dm in ('02', '03', '04', '05', '06')
```

### 2. 状态变更查询模式
```sql
from hx_dj.dj_nsrxx a 
inner join (
    select b.*
    ,row_number() over(partition by b.djxh order by b.lrrq desc) rn
    from hx_dj.DJ_NSRZTBGXXB b  
    where b.nsrzt_dm = '目标状态'
) c on a.djxh = c.djxh 
where a.kqccsztdjbz = 'N'
    and c.rn = 1
```

### 3. 税款入库查询模式
```sql
with rkje as (
    -- 入库金额
),
thje as (
    -- 退还金额
)
select ... from (
    select ... from rkje
    union all
    select ... from thje
) jg 
group by ...
```

## 征收项目代码对照

| 代码 | 税种名称 |
|------|----------|
| 101 | 增值税 |
| 10101 | 增值税-国内增值税 |
| 10104 | 企业所得税 |
| 102 | 消费税 |
| 103 | 企业所得税（旧） |
| 104 | 个人所得税 |
