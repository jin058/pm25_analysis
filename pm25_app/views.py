from django.shortcuts import render
from django.utils import timezone
from .models import Pm25TimeTrend, Pm25MeteorCorr  # 导入需要的模型


# 1. PM25时间趋势视图（合并重复定义，用ORM查询）
def pm25_time_trend(request):
    """PM25时间趋势视图：支持动态筛选，查询数据并传递给模板"""
    # 1. 获取前端筛选参数（默认值适配数据）
    region = request.GET.get('region', '武汉市')
    area_type = request.GET.get('area_type', '全市')
    time_type = request.GET.get('time_type', 'month')  # month=按月，year=按年

    # 2. ORM动态查询（筛选地区+区域类型，避免硬编码SQL）
    query_set = Pm25TimeTrend.objects.filter(
        region=region,
        area_type=area_type
    )

    # 3. 按时间维度处理数据（按月/按年）
    if time_type == 'month':
        # 按月排序：提取year_month（如2018-01）和avg_pm25
        query_set = query_set.order_by('year_month')
        trend_data = query_set.values('year_month', 'avg_pm25')
        x_axis = [item['year_month'] for item in trend_data]  # x轴：年月
    else:
        # 按年排序：从year_month提取年份（如2018-012018），再分组求平均
        # 注：若模型有单独year字段，可直接用query_set.values('year', 'avg_pm25')
        query_set = query_set.order_by('year_month')
        trend_data = query_set.values('year_month', 'avg_pm25')
        # 提取年份并去重计算年均值（避免同一年多月份重复）
        year_data = {}
        for item in trend_data:
            year = item['year_month'][:4]  # 从2018-01提取2018
            if year not in year_data:
                year_data[year] = []
            year_data[year].append(item['avg_pm25'])
        # 计算每年平均值
        x_axis = list(year_data.keys())
        trend_data = [{'year': year, 'avg_pm25': round(sum(vals)/len(vals), 1)} for year, vals in year_data.items()]

    # 4. 格式化为ECharts所需列表
    y_axis = [round(item['avg_pm25'], 1) for item in trend_data]  # y轴：PM25均值（保留1位小数）

    # 5. 从模型获取真实相关性数据（替换示例数据）
    corr_data = Pm25MeteorCorr.objects.filter(region=region, meteor_factor='平均气温').first()
    correlation = {
        'factor': corr_data.meteor_factor if corr_data else '温度',
        'trend': corr_data.corr_description if corr_data else '负'
    }

    # 6. 传递数据到模板
    context = {
        'region': region,
        'area_type': area_type,
        'time_type': time_type,
        'x_axis': x_axis,
        'y_axis': y_axis,
        'correlation': correlation  # 真实相关性数据
    }
    return render(request, 'pm25_app/pm25_time_trend.html', context)


# 2. 原始数据表视图（用ORM查询pm25_time_trend表，替换不存在的original_data表）
def original_data(request):
    # 1. 获取前端筛选参数
    region = request.GET.get('region', '武汉市')
    area_type = request.GET.get('area_type', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    today = timezone.now().date()  # 限制日期选择不超过当前

    # 2. ORM动态筛选（查询pm25_time_trend表，适配模型字段）
    query_set = Pm25TimeTrend.objects.filter(region=region)

    # 补充区域类型筛选（若有参数）
    if area_type:
        query_set = query_set.filter(area_type=area_type)

    # 补充日期筛选（按year_month匹配，如2018-01）
    if start_date:
        start_month = start_date[:7]  # 把2018-01-01转为2018-01
        query_set = query_set.filter(year_month__gte=start_month)
    if end_date:
        end_month = end_date[:7]
        query_set = query_set.filter(year_month__lte=end_month)

    # 3. 按年月排序
    query_set = query_set.order_by('year_month')

    # 4. 传递数据到模板（前端表格字段需与模型字段匹配）
    context = {
        'original_data': query_set,  # ORM查询结果，直接在模板循环
        'today': today,
        'region': region,
        'area_type': area_type,
        'start_date': start_date,
        'end_date': end_date
    }
    return render(request, 'pm25_app/original_data.html', context)
