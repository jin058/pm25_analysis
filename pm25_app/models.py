from django.db import models
from django.db.models import UniqueConstraint  # 用于组合主键

# 模型1：PM25时间趋势表（不变）
class Pm25TimeTrend(models.Model):
    region = models.CharField(max_length=50, verbose_name="地区")
    area_type = models.CharField(max_length=50, verbose_name="区域类型")
    year_month = models.CharField(max_length=10, db_column='`year_month`', verbose_name="年月")
    avg_pm25 = models.FloatField(null=True, verbose_name="PM2.5月均浓度")
    max_pm25 = models.FloatField(null=True, verbose_name="PM2.5月最高浓度")
    min_pm25 = models.FloatField(null=True, verbose_name="PM2.5月最低浓度")

    class Meta:
        db_table = 'pm25_time_trend'
        verbose_name = "PM25时间趋势"
        verbose_name_plural = verbose_name
        # 添加组合主键（避免默认id）
        UniqueConstraint(fields=['region', 'year_month', 'area_type'], name='pm25_time_trend_pk')

# 模型2：区域PM25对比表（不变）
class AreaPm25Comparison(models.Model):
    region = models.CharField(max_length=50, verbose_name="地区")
    area_type = models.CharField(max_length=50, verbose_name="区域类型")
    avg_pm25 = models.FloatField(null=True, verbose_name="PM2.5年均浓度")
    avg_aqi = models.FloatField(null=True, verbose_name="AQI年均值")
    good_days_ratio = models.FloatField(null=True, verbose_name="优良天数占比（%）")
    primary_pollutant = models.CharField(max_length=50, null=True, verbose_name="主要污染物")

    class Meta:
        db_table = 'area_pm25_comparison'
        verbose_name = "区域PM25对比"
        verbose_name_plural = verbose_name
        UniqueConstraint(fields=['region', 'area_type'], name='area_pm25_comparison_pk')

# 模型3：PM25与气象相关性表（核心修复：添加组合主键）
class Pm25MeteorCorr(models.Model):
    region = models.CharField(max_length=50, verbose_name="地区")  # 主键字段1
    meteor_factor = models.CharField(max_length=50, verbose_name="气象因素")  # 主键字段2
    correlation_coeff = models.FloatField(null=True, verbose_name="相关系数")
    corr_description = models.CharField(max_length=50, null=True, verbose_name="相关性描述")
    data_count = models.IntegerField(null=True, verbose_name="数据条数")

    class Meta:
        db_table = 'pm25_meteor_corr'
        verbose_name = "PM25与气象相关性"
        verbose_name_plural = verbose_name
        # 关键：用region+meteor_factor作为组合主键，替代默认id
        UniqueConstraint(fields=['region', 'meteor_factor'], name='pm25_meteor_corr_pk')

# 模型4：空气质量等级季节分布表（不变，添加组合主键）
class QualityLevelBySeason(models.Model):
    region = models.CharField(max_length=50, verbose_name="地区")
    area_type = models.CharField(max_length=50, verbose_name="区域类型")
    year = models.CharField(max_length=4, verbose_name="年份")
    season = models.CharField(max_length=10, verbose_name="季节")
    quality_level = models.CharField(max_length=50, verbose_name="空气质量等级")
    day_count = models.IntegerField(null=True, verbose_name="天数")
    percentage = models.FloatField(null=True, verbose_name="占比（%）")

    class Meta:
        db_table = 'quality_level_by_season'
        verbose_name = "空气质量等级季节分布"
        verbose_name_plural = verbose_name
        UniqueConstraint(fields=['region', 'area_type', 'year', 'season', 'quality_level'], name='quality_level_by_season_pk')

# 模型5：监测站PM25排名表（不变，添加组合主键）
class StationPm25Ranking(models.Model):
    region = models.CharField(max_length=50, verbose_name="地区")
    area_type = models.CharField(max_length=50, verbose_name="区域类型")
    station_name = models.CharField(max_length=100, verbose_name="监测站名称")
    year = models.CharField(max_length=4, verbose_name="年份")
    avg_pm25 = models.FloatField(null=True, verbose_name="PM2.5年均浓度")
    rank = models.IntegerField(null=True, db_column='`rank`', verbose_name="排名")

    class Meta:
        db_table = 'station_pm25_ranking'
        verbose_name = "监测站PM25排名"
        verbose_name_plural = verbose_name
        UniqueConstraint(fields=['region', 'station_name', 'year'], name='station_pm25_ranking_pk')
