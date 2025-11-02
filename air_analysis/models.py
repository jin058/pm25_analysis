from django.db import models

class AirQualityData(models.Model):
    """武汉空气质量与气象数据模型（对应HDFS中的清洗后数据）"""
    # 基础信息字段
    region = models.CharField(max_length=50, verbose_name="地区")
    date = models.DateField(verbose_name="日期")
    area_type = models.CharField(max_length=50, verbose_name="区域类型")
    station_name = models.CharField(max_length=100, verbose_name="监测站名称")
    
    # 空气质量核心指标
    aqi = models.FloatField(verbose_name="AQI指数")
    primary_pollutant = models.CharField(max_length=50, verbose_name="首要污染物")
    pm25 = models.FloatField(verbose_name="PM2.5浓度")
    pm10 = models.FloatField(verbose_name="PM10浓度")
    o3 = models.FloatField(verbose_name="O3浓度")
    so2 = models.FloatField(verbose_name="SO2浓度")
    no2 = models.FloatField(verbose_name="NO2浓度")
    co = models.FloatField(verbose_name="CO浓度")
    quality_level = models.CharField(max_length=20, verbose_name="空气质量等级")
    
    # 气象因素字段
    avg_temp = models.FloatField(verbose_name="平均气温")
    min_temp = models.FloatField(verbose_name="最低气温")
    max_temp = models.FloatField(verbose_name="最高气温")
    rainfall = models.FloatField(verbose_name="降雨量")
    avg_wind_speed = models.FloatField(verbose_name="平均风速")
    avg_humidity = models.FloatField(verbose_name="平均湿度")
    avg_pressure = models.FloatField(verbose_name="平均气压")
    weather_condition = models.CharField(max_length=50, verbose_name="天气状况")

    class Meta:
        verbose_name = "空气质量与气象数据"
        verbose_name_plural = "空气质量与气象数据"
        db_table = "air_quality_data"  # 自定义数据库表名（可选，便于识别）
